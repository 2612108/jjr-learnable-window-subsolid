# Protocol v1: learnable intensity windowing for ground-glass and part-solid nodule detection on chest CT

Status: written 13 December 2026, BEFORE any model of this study is trained. Changes after this commit are dated amendments.
Working title: "Learning the intensity window for subsolid lung nodule detection: a prespecified paired comparison on external screening CT."

## 1. Background and gap
- Detectors and malignancy models perform worse on subsolid (ground-glass, part-solid) than solid nodules. Our previous audits found this (unpublished group work, not cited until published). Clinical CAD studies report the same.
- Every CT detector we know of uses one fixed intensity window, usually a lung window of about −1000 to 400 HU, compressed to 8 bits. Ground-glass attenuation (about −800 to −300 HU) then falls into a narrow band of gray levels.
- Learnable intensity windowing exists for brain and abdominal CT (CIBM 2025). No nodule or ground-glass study was found (novelty scans in ~/ggn_ideas, 13/12/2026).

## 2. Question and hypotheses
- **Q:** Does letting the detector learn its own intensity transfer function raise sensitivity for subsolid nodules at a fixed false-positive rate, without lowering sensitivity for solid nodules?
- **H1 (primary):** On the external NLST set, arm A1 (learnable per-slice transfer function) has higher subsolid sensitivity than arm A0 (fixed lung window) at the operating point, with the same detector (YOLO11n).
- **H2 (key secondary, safety):** A1 is non-inferior to A0 for solid nodules, with a margin of −0.03 in sensitivity.

## 3. Data (all public; participant-level splits)
- **Development:** LIDC-IDRI. Identical to the earlier detector study:
  - same scans (slice thickness ≤ 2.5 mm);
  - same reference nodules (≥ 3 of 4 readers, ≥ 3 mm);
  - same participant split (seed 13: 629 training, 89 validation, 179 test scans);
  - same 1-mm resampled volumes (~/paper13/data/vol).
- **Primary external test:** LIDC-annot-NLST501 (TCIA, CC BY 4.0, doi:10.7937/Y2DX-E334). 492 available series and 1,612 reference nodules (≥ 2 readers, ≥ 3 mm), as before (~/paper13/data/vol_nlst501).
  - **Nodule type** = median of the readers' 3-level texture ratings (tl_texture: GGO/non-solid = 1, part-solid/mixed = 2, solid = 3), taken from the TCIA annotations table and linked to each reference nodule by finding_id, volume and a 10-mm centroid rule.
  - Median ≤ 1.5 is nonsolid, 2 is part-solid, 2.5–3 is solid. A median of exactly 2.5 counts as solid (conservative).
  - Subsolid = nonsolid + part-solid. Data gate (13/12/2026): 1,154 solid, 365 part-solid, 91 nonsolid, 2 unknown.
- **Secondary test:** LIDC-IDRI test set (237 nodules, 36 subsolid by median LIDC texture rating: 1–2 nonsolid, 3–4 part-solid, 5 solid).
- **Limitation, stated in advance:** reader texture agreement in NLST501 is low (Krippendorff's alpha 0.228, per the data documentation). A sensitivity analysis uses only nodules where ≥ 75% of readers agree on subsolid vs solid.

## 4. Input encoding (identical for all arms)
- **Window bank.** For each axial 1-mm slice, the HU range −1000 to 400 is split into K = 8 contiguous windows of 175 HU. Each window is mapped linearly to 0–255 and clipped. Values below −1000 HU give 0 in all channels; values above 400 HU give 255 in all channels.
- **Input tensor.** 2.5D, with slices at z − 2, z and z + 2 mm. That gives 24 channels of 512 × 512, built on the fly from the stored volumes (no images written).
- **Why the bank works.** The mean of the 8 bank channels of one slice equals the fixed lung window exactly. So a front-end with weights 1/8 reproduces the baseline.
- **Front-end adapter.** Placed before the unchanged COCO-pretrained detector, it maps 24 → 3 channels:
  - **A0, fixed lung window (baseline):** grouped 1 × 1 convolution with weights fixed at 1/8 per slice and bias 0. Not trainable.
  - **A1, learnable per-slice transfer function (primary):** the same grouped 1 × 1 convolution, shared across the 3 slices (8 weights + 1 bias), initialized at A0 and trained with the detector. Because each channel is a clipped ramp, the output is a learnable piecewise-linear intensity transfer function of HU.
  - **A2, learnable cross-slice mixing (secondary):** an unconstrained 1 × 1 convolution, 24 → 3 (72 weights + 3 biases), initialized at A0 and trained.
- **Augmentation.** HSV color augmentation is switched off for all arms, because it is meaningless on bank channels. All other settings follow the earlier recipe.

## 5. Detectors and training
- **Primary detector:** YOLO11n (best validation CPM in the earlier study).
- **Secondary detector:** YOLO26n (newest version).
- **Library:** ultralytics 8.4.231. Same recipe for all arms:
  - 100 epochs, image size 512, batch 32, default optimizer;
  - mosaic off in the last 10 epochs;
  - patience 30 on validation fitness.
- **Training images:** the same positive slices plus an equal number of random nodule-free slices as before (same lists).
- **Runs:**
  - YOLO11n: A0, A1, A2 × seeds 0, 1, 2 (9 runs).
  - YOLO26n: A0, A1 × seed 0 (2 runs).
  - Order: seed 0 of every arm first, then seeds 1 and 2.
- **Checkpoint:** the best-on-validation checkpoint (ultralytics best.pt). No test set is used for any choice.

## 6. Inference, linking and scoring (unchanged from the earlier study)
- Whole-volume inference with confidence ≥ 0.01.
- 3D linking with the gap-tolerant rule, plus the unit test.
- Candidate center = confidence-weighted centroid; score = maximum confidence.
- **Hit:** candidate center within the nodule radius (LUNA16 rule). Irrelevant findings count neither as hits nor as false positives.
- **Operating point:** score threshold giving 1 false positive per scan on the LIDC validation set, separately for each run. Applied unchanged to both test sets.

## 7. Endpoints
- **Primary:** difference in subsolid sensitivity at the operating point, A1 minus A0, YOLO11n, on NLST.
  - For each arm, a nodule's detection is averaged over the 3 seeds, giving a per-nodule detection fraction.
  - Sensitivity = mean of these fractions over subsolid reference nodules.
  - 95% CI from 10,000 participant-level paired bootstrap resamples.
  - **H1 is supported if the lower CI bound is > 0 and H2 holds.**
- **H2:** solid sensitivity difference, A1 minus A0 (same method). Non-inferior if the lower CI bound is > −0.03.
- **Secondary:**
  1. A2 vs A0 and A2 vs A1 (same method).
  2. Same contrasts on the LIDC test set.
  3. Nonsolid-only and part-solid-only subgroups; size bins 3–<6, 6–<10, 10–<20 and ≥ 20 mm.
  4. CPM (7 FROC points) per arm, with bootstrap CI; FP/scan realized at the operating point.
  5. YOLO26n replication of A1 vs A0 (seed 0).
  6. Size-adjusted model: logistic GEE of detection on arm × subsolid + log diameter, participant clusters (statsmodels).
  7. The learned transfer functions (A1), plotted per seed with the HU bands of ground-glass and solid tissue.
  8. Sensitivity analysis restricted to nodules with high reader agreement on type (≥ 75%).
- **Descriptive:** parameters, GFLOPs, training time per epoch, inference time per scan measured in one controlled run on the same GPU.

## 8. Statistics and multiplicity
- One primary hypothesis (H1 with the H2 condition). Secondary contrasts are reported with 95% CIs and are not used for claims.
- A bootstrap resamples participants and keeps all their nodules.

## 9. Deviations and reporting
- Any change is logged as a dated amendment before the affected analysis.
- All results are reported, including negative ones.
- No manual tuning per arm.
- The test sets are evaluated once, after all runs of an arm are finished.

## 10. Planned compute
About 11 runs × 6 h on one RTX 3060 (12 GB), plus inference: about 4 days. One GPU job at a time.

---
## Amendment 1 (13 December 2026, BEFORE any training; user decisions of the same day)
1. **Arm A3, fixed hand-picked multi-window (YOLO11n, seeds 0–2).**
   - Input: per slice 3 fixed windows, (−850, −350), (−1000, 400) and (−160, 240) HU, each mapped linearly to 0–255. 2.5D gives 9 channels.
   - Adapter: learnable 1 × 1 convolution 9 → 3, initialized so that its output equals the lung-window channels (A0). Trained with the detector.
   - A3 vs A2 tests hand-picked windows against the fine window bank, with the same learnable mixing. A3 vs A0 is a secondary contrast.
2. **Non-YOLO detector: MONAI RetinaNet 3D** (monai 1.6.0, Apache-2.0; ResNet backbone + FPN, as in the MONAI LUNA16 detection tutorial).
   - Arms: A0 (lung window, 1 channel) and A1 (bank of 8 windows, 1 × 1 × 1 adapter 8 → 1 initialized at 1/8, learnable). Seed 0.
   - Same LIDC split, same 1-mm volumes, boxes from the reference nodules (center and mean diameter).
   - The training patch size and batch are chosen in a memory-only smoke test on training scans and are identical for both arms. The epoch budget is fixed before training, in a dated note in this file.
   - Inference covers the whole volume (sliding window). Scoring, hit rule and operating point are as in section 6.
   - A1 vs A0 subsolid and solid sensitivity on NLST: secondary endpoint (replication in another detector family).
3. **Order of runs:**
   - YOLO11n seed 0: A0, A1, A2, A3.
   - RetinaNet: A0, A1.
   - YOLO11n seeds 1–2: A0–A3.
   - YOLO26n: A0, A1.

---
## Amendment 2 (13 December 2026, BEFORE any training; user decision of the same day)
**Descriptive secondary analysis: vessel and pleural context (no new training arm).**
- Tool: multiscale Frangi vesselness, skimage.filters.frangi.
  - Settings: black_ridges=False; sigmas 1.0, 1.5, 2.0 and 2.5 voxels on the 1-mm volumes; default alpha = beta = 0.5.
  - Input: HU clipped to −1000..300.
  - Computed in a 48-mm cube around each reference nodule and each false-positive candidate. Never used as a model input.
- Per reference nodule:
  - **vessel contact** = maximum vesselness in a shell from r to r + 3 mm, where r = half the mean diameter;
  - **pleural contact** = lung-mask boundary within r + 2 mm. Lung mask: HU < −400, largest two connected components, holes filled.
- Per false-positive candidate at the 1 FP/scan operating point: **tubular** = vesselness at the candidate centre ≥ the median vesselness at reference-nodule centres.
- Descriptive outputs, no hypothesis tests beyond paired bootstrap CIs:
  - A1 − A0 subsolid sensitivity by vessel contact (tertiles) and by pleural contact (yes/no), on NLST;
  - share of tubular false positives per arm.
- All thresholds above are fixed here, before any detector output exists.

---
## Operational note (13 December 2026, 19:00 UTC; no change to any endpoint or setting)
- The memory guard stopped YOLO11n A0 seed 0 in epoch 72 on a swap reading, with 11.8 GB of RAM still available. The guard rule now looks at available RAM and memory stall, not at swap alone.
- The run continues from the checkpoint of epoch 71 (weights, EMA, optimizer, early-stopping state). As usual in ultralytics, the live weights restart from the EMA weights, and the random-number state is not restored.
- Before continuing, a check showed that the earlier resume code would have reset the first convolution. It was corrected, and `src/test_resume.py` confirms that all 501 tensors are restored. No earlier run had been resumed from a saved epoch.
- The paper will state that this run was resumed once.
- Addendum (13 December 2026, 20:40 UTC): A0 seed 0 stopped early at epoch 86 (patience 30). Its best-on-validation checkpoint is epoch 56, saved before the interruption at epoch 71. The resumed part therefore did not change the model that is evaluated.
- Addendum (14 December 2026, 00:55 UTC): the guard also stopped YOLO11n A1 seed 0 in epoch 32 (disk stall caused by a file search; 13 GB of RAM available). It continues from the checkpoint of epoch 31, with all 501 tensors checked. The guard now needs low available RAM as well. Any arm that was resumed will be listed in the paper.
- 14 December 2026, 01:00 UTC: training paused at epoch 31 of A1 seed 0 for scheduling reasons (another manuscript has a deadline). No result was inspected for this decision. It will continue from the same checkpoint.

---
## RetinaNet settings (14 December 2026, 23:00 UTC; fixed BEFORE any RetinaNet training, as required by Amendment 1)
- YOLO11n seed 0 is finished for A0-A3. Only slice-level LIDC validation metrics printed by the training program have been seen. No whole-volume sensitivity was computed for any arm on any set.
- Memory and timing test on training scans (A1, the larger arm): patches of 128 x 128 x 64 voxels with batch 4 use 4.8 GB and 0.95 s per iteration; 160 x 160 x 80 with batch 4 uses 9.1 GB and 1.84 s; 192 x 192 x 96 with batch 2 uses 7.9 GB.
- **Fixed for both arms:** patch 128 x 128 x 64, batch 4, 40,000 iterations (160,000 patches), about half of the patches centred near a reference nodule, random flips, SGD with a one-cycle learning rate (maximum 0.01), training from scratch, seed 0. The final weights are used; there is no checkpoint selection.
- Whole-volume inference: sliding window of 256 x 256 x 128 voxels with 25% overlap, score threshold 0.01, at most 300 detections per scan.
- Corrected before training: a device error in whole-volume inference, and resuming after an interruption (checkpoint every 1,000 iterations, same patch order).
- The guard restarts part 2 of the queue (src/queue2.sh): RetinaNet A0 and A1, then YOLO11n seeds 1 and 2. YOLO26n follows later.
