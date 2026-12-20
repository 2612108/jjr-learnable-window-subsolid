# Draft v1: manuscript text (Markdown; not yet in the Springer template)

> **Journal rules:** follows `manuscript/COMPLIANCE_JJR.md` (Japanese Journal of Radiology author guide, received 19/12/2026), which replaces the earlier assumptions.
> - Original article: text ≤ 4,500 words excluding references; ≤ 8 figures; no stated reference limit (39 used).
> - Structured abstract ≤ 300 words (Purpose; Materials and methods; Results; Conclusion); 4–6 keywords; secondary abstract ≤ 50 words for Editorial Manager.
> - Vancouver references in square brackets; ≤ 6 authors, else first 6 + "et al".
> - Single-blind review: no anonymization.
> - Headings: Introduction, Materials and methods, Results, Discussion; the Conclusion is a subheading at the end of the Discussion (3 heading levels at most).
>
> **Open placeholders:** `[[WORDCOUNT]]` (filled automatically in the .docx) and `https://github.com/2612108/jjr-learnable-window-subsolid` (the repository is made public on submission day). YOLO26n (protocol secondary 5) and the inference timing were filled on 19/12 from `results/analysis.json` (rerun 2026-12-19) and `results/timing.json`. CRediT roles were filled on 19/12. Do not submit while any placeholder remains.
>
> **Number source:** every result is copied from `results/analysis_summary.md` / `analysis.json` (primary analysis, generated 2026-12-18 15:47) and `results/amend2_summary.md` / `amend2.json` (Amendment 2, generated 2026-12-18 19:56). On 19/12, `src/analysis.py` was rerun after the YOLO26n runs finished; every number already in `analysis.json` was unchanged, and the YOLO26n rows were added. Inference times are from `results/timing.json` (`src/timing.py`, 19/12). Post hoc numbers (revision of 19/12 after the mock review) are copied from `results/posthoc_summary.md` / `posthoc.json` (generated 2026-12-18 23:36) and are labeled post hoc in the text. Numbers taken from other sources are listed under "Notes for the authors" at the end of this file.

---

## Title page

**Title:** Learnable CT intensity transfer function and subsolid nodule detection by a lightweight detector: a prespecified negative comparison on external screening CT

**Running title:** Learnable intensity transfer function and subsolid nodule detection

**Authors:**
- Quang-Tuyen Lai (first author)
- Thanh-Nghia Nguyen (corresponding author)

**Affiliation (both authors):** Faculty of Electrical and Electronics Engineering, HCMC University of Technology and Engineering, 1 Vo Van Ngan Street, Ho Chi Minh City 700000, Vietnam

**Corresponding author:** Thanh-Nghia Nguyen, nghiant@hcmute.edu.vn

**ORCID:** Quang-Tuyen Lai 0009-0003-9898-9696; Thanh-Nghia Nguyen 0000-0001-7366-2257

**Manuscript type:** Original article

**Word count (text, excluding abstract, references, tables and figure captions):** [[WORDCOUNT: fill from the final .docx]]

**Acknowledgments:** The authors acknowledge the National Cancer Institute and the Foundation for the National Institutes of Health, and their critical role in the creation of the free publicly available LIDC/IDRI Database used in this study. The authors thank the creators of the LIDC-annot-NLST501 collection and The Cancer Imaging Archive for making the data public.

---

## Abstract

**Purpose:** Lung nodule detectors miss more ground-glass and part-solid (subsolid) nodules than solid ones. We tested whether a learnable intensity transfer function raises subsolid sensitivity over a fixed linear lung-window mapping at the same input precision.

**Materials and methods:** In this prespecified study, a 2.5D detector (YOLO11n) was trained on LIDC-IDRI (629 scans) with three seeds per arm. The baseline arm (A0) averaged eight 175-Hounsfield-unit (HU) windows into a fixed lung window (−1000 to 400 HU). Arm A1 learned a piecewise-linear transfer function from them (nine parameters). The external test set was LIDC-annot-NLST501 (492 participants; 1,612 reference nodules, 456 subsolid). The primary endpoint was the A1 − A0 subsolid sensitivity difference at 1 false positive per scan (set on LIDC-IDRI validation), with participant-level bootstrap 95% confidence intervals (CIs). The hypothesis required a lower bound above 0 and solid non-inferiority (margin −3 percentage points [pp]).

**Results:** Subsolid sensitivity was 35.0% with A1 and 36.3% with A0 (−1.3 pp; 95% CI −3.5 to +0.9). The hypothesis was not supported. Seed-averaged solid sensitivity met non-inferiority (+1.1 pp; −0.2 to +2.4), but per-seed differences varied (standard deviation 2.27 pp). All-nodule sensitivity was lower with A1 on the LIDC-IDRI test set (−2.0 pp; −3.7 to −0.3). In a single-seed YOLO26n replication, subsolid (−3.5 pp; −7.0 to +0.0) and all-nodule (−2.3 pp; −4.1 to −0.5) sensitivity were lower with A1. Its solid non-inferiority was not shown (−1.8 pp; −3.9 to +0.2). The competition performance metric favored A1 (+0.010; +0.000 to +0.019). With high reader agreement on type, subsolid sensitivity favored A0 (−2.4 pp; −4.7 to −0.1). Channel mixing and 3D RetinaNet showed no subsolid gain.

**Conclusion:** At the prespecified operating point, a learnable intensity transfer function gave no evidence of improved subsolid nodule detection by a lightweight detector on external screening computed tomography.

**Keywords:** Lung neoplasms; Pulmonary nodule; Computed tomography; Deep learning; Computer-aided detection

**Secondary abstract (≤ 50 words, for Editorial Manager):** We tested whether a lightweight lung nodule detector finds more ground-glass and part-solid nodules when it learns its own CT intensity transfer function. On external screening CT, it did not raise subsolid sensitivity (−1.3 percentage points; 95% CI −3.5 to +0.9).

---

## Introduction

Low-dose computed tomography (CT) screening reduces lung cancer mortality [1]. Screening programs and nodule guidelines treat subsolid nodules as a separate group [2-4]. These nodules include pure ground-glass (nonsolid) and part-solid nodules. Many of them belong to the adenocarcinoma spectrum, and part-solid nodules carry a substantial cancer risk [5, 6].

Artificial intelligence (AI) detectors now support CT reading in routine practice and screening [7, 8]. Studies from Japan report high nodule sensitivity [9] and improved reader sensitivity [10] with deep-learning detectors. However, performance depends on slice thickness, dose and reconstruction [11, 12]. In a phantom study, no method detected 3-mm ground-glass nodules at any dose [12]. Commercial systems and radiologists also showed different weakness profiles [13]. Computer-aided detection of subsolid nodules has remained difficult for more than a decade [14-17].

One plausible cause is how CT numbers are mapped to the detector input. Ground glass is a hazy increase in lung attenuation that does not hide the vessels [18]. Its CT numbers lie roughly between −800 and −300 Hounsfield units (HU). Most CT detectors receive one fixed linear lung window, for example −1000 to 400 HU. A linear window gives every HU interval the same share of the input range, so the ground-glass band receives about one third of it. A learnable transfer function could instead give this band a larger share. Multi-window inputs and trainable window layers have helped deep learning on CT, notably for intracranial hemorrhage [19-21]. We found no study that let a lung nodule detector learn its own intensity mapping and tested the effect on subsolid nodules.

We therefore asked a narrow question about fixed versus learnable contrast allocation. Does a learnable piecewise-linear transfer function raise subsolid sensitivity over a fixed linear lung-window mapping at the same input precision? The comparison was made at a fixed false-positive rate and required no loss of solid sensitivity. We fixed the hypotheses, arms, endpoints and margin in a protocol before any training. We tested them on external screening CT with multi-reader type ratings and report the negative result in full.

## Materials and methods

### Ethics, study design and reporting

This retrospective study used only public, de-identified CT data from The Cancer Imaging Archive. The original collections were approved by the institutional review boards of the contributing institutions [1, 22, 23]. Under the data-use terms, this secondary analysis of public de-identified data required no additional ethics review or informed consent. The study followed the Declaration of Helsinki.

This was a prespecified comparison of input encodings for one detector (Fig. 1). The protocol (version 1) and both amendments were committed to a Git repository on 13 December 2026 (commits 3f852fc, a3c3ea7 and c2ab057). This was before any model of this study was trained. Later notes recorded operational events only and changed no endpoint. The repository, with its full commit history, will be made public at submission. Implementation details and supplementary tables are given in Online Resource 1. We followed CLAIM 2024 [24] (checklist in Online Resource 2) and the relevant items of TRIPOD+AI [25].

All models were trained on one NVIDIA GeForce RTX 3060 graphics processing unit with 12 GB memory (NVIDIA, Santa Clara, CA, USA). The software was Python 3.12.3 (Python Software Foundation, Wilmington, DE, USA) with PyTorch 2.15.0 (Linux Foundation, San Francisco, CA, USA) and ultralytics 8.4.231 (Ultralytics Inc., Frederick, MD, USA) for YOLO. RetinaNet used PyTorch 2.11.0 with MONAI 1.6.0 (MONAI Consortium).

### Use of a large language model

Claude Opus 5.5 (Anthropic, San Francisco, CA, USA) assisted with the analysis code, the prespecified analyses and drafting. It chose no hypothesis, endpoint, margin or threshold. The authors reran the analyses, checked every number against the result files and take full responsibility for the content.

### Data

The development data were LIDC-IDRI [22, 26, 27]. We used every scan with slice thickness ≤ 2.5 mm. A reference nodule had marks from at least 3 of 4 readers and a mean diameter of at least 3 mm. Other findings were "irrelevant" and were neither hits nor false positives. Scans were split by participant (random seed 13) into 629 training, 89 validation and 179 test scans. These held 834, 121 and 237 reference nodules. On LIDC-IDRI, nodule type came from the median of the 5-level reader texture score: 1–2 nonsolid, 3–4 part-solid and 5 solid. The LIDC-IDRI test set held 36 subsolid nodules (22 nonsolid, 14 part-solid) and 201 solid nodules.

The external test set was LIDC-annot-NLST501 (hereafter NLST501) [23]. It provides LIDC-style multi-reader marks on CT scans of the National Lung Screening Trial [1]. Each of its 501 annotated series comes from a different participant, so no participant contributed two time points. Nine series carried only whole-lung segmentations and no nodule marks. Preprocessing of NLST501 was reused from a separate study by the authors (under review); no detector output from that study was used here. It kept the 492 series (492 participants) with at least one nodule mark. Of these, 457 participants had at least one reference nodule. A reference nodule had marks from at least 2 readers and a diameter of at least 3 mm, giving 1,612 reference nodules. The two reader thresholds (≥ 3 of 4 on LIDC-IDRI, ≥ 2 on NLST501) were fixed in the protocol, as in that study.

On NLST501, nodule type was the median of the linked 3-level reader texture ratings: ground-glass/nonsolid (1), part-solid/mixed (2) and solid (3). This scale is coarser than the 5-level LIDC-IDRI score, so a median of 2.5 lies between part-solid and solid. The protocol counted it as solid, a conservative choice that keeps uncertain nodules out of the primary subsolid set. This gave 1,154 solid, 365 part-solid and 91 nonsolid nodules, and 2 of unknown type. The 456 subsolid nodules (nonsolid plus part-solid) formed the primary analysis set. The type file was committed before any training (see Deviations).

All CT volumes were linearly resampled along *z* to 1-mm slices and stored in HU. In-plane spacing was kept native, and detector inputs were built on the fly.

### Input encoding and front-end arms

All arms shared the same input bank. For each axial slice, the range −1000 to 400 HU was split into *K* = 8 contiguous windows of 175 HU. Window *k* had lower edge $L_k = -1000 + 175(k-1)$ HU. Each window mapped HU linearly to 0–255 and clipped. The detector divides images by 255, so channel *k* of a slice is

$$c_k(h) = \min\!\left(1,\ \max\!\left(0,\ \frac{h - L_k}{175}\right)\right), \qquad k = 1,\dots,8, \tag{1}$$

where *h* is the CT number in HU. Each channel was stored with 256 levels (about 0.7 HU per step) before division. The input was 2.5D, with slices at *z* − 2, *z* and *z* + 2 mm. This gave 24 channels of 512 × 512 pixels.

A small front-end adapter mapped the 24 channels to 3 channels. Its output entered the unchanged first layer of the COCO-pretrained detector. For slice *s* and arm A0 or A1, the adapter output is

$$y_s(h) = \sum_{k=1}^{8} w_k\, c_k(h) + b. \tag{2}$$

- **A0, fixed lung window (baseline):** $w_k = 1/8$ and $b = 0$, not trainable. Equation (2) then equals $\min(1, \max(0, (h+1000)/1400))$, the usual linear lung window. Averaged in floating point without re-quantization, A0 keeps about 2,000 distinct levels (about 0.7 HU per step), more than a standard 8-bit image. A0 and A1 thus differ in contrast allocation, not in input precision.
- **A1, learnable transfer function (test arm):** the 8 weights and 1 bias of Eq. (2) were shared across the 3 slices. They started at the A0 values and were trained with the detector. Because each $c_k$ is a clipped ramp, $y_s(h)$ is a learnable piecewise-linear function of HU with breakpoints every 175 HU.
- **A2, learnable cross-slice mixing (secondary):** an unconstrained 1 × 1 convolution from 24 to 3 channels (72 weights and 3 biases), started at A0.
- **A3, three fixed windows (secondary, Amendment 1):** for each slice, three fixed windows of −850 to −350 HU, −1000 to 400 HU and −160 to 240 HU (9 channels). A learnable 1 × 1 convolution from 9 to 3 channels (27 weights and 3 biases) started at the lung-window channels.

### Detectors and training

The primary detector was YOLO11n [28] in the ultralytics library. Every arm used the same recipe: COCO-pretrained weights, 100 epochs at most, image size 512, batch 32 and early stopping with patience 30 on validation fitness. The optimizer was the ultralytics "auto" setting. Per the training logs, it resolved to MuSGD with an initial learning rate of 0.01 and momentum 0.9 in every run. The adapter parameters were updated by the same optimizer and schedule (Online Resource 1). Mosaic augmentation was switched off in the last 10 epochs. Hue, saturation and value augmentation was switched off for all arms. Training images were all LIDC-IDRI slices with a reference nodule box, plus an equal number of random nodule-free slices at least 4 mm from any nodule slice. This gave 15,888 training and 2,078 validation images. Each YOLO11n arm was trained with seeds 0, 1 and 2, and the best-on-validation checkpoint was used. No test set was used for any choice.

Two replications were prespecified. YOLO26n was trained for A0 and A1 with seed 0 (protocol secondary 5). A 3D RetinaNet [29] from MONAI tested a non-YOLO detector family (Amendment 1). It used a ResNet-50 backbone [30] with a feature pyramid network [31]. RetinaNet A0 received the lung window as 1 channel. RetinaNet A1 received the 8-window bank and a learnable 1 × 1 × 1 adapter from 8 to 1 channel, started at 1/8. Its settings were fixed in a dated note before training. It was trained from scratch with seed 0 for 40,000 iterations, and the final weights were kept (Online Resource 1).

### Inference, linking and scoring

YOLO inference ran on every 1-mm slice (confidence ≥ 0.01, non-maximum suppression with intersection-over-union 0.5). Boxes on consecutive slices were linked greedily into 3D candidates. The candidate center was the confidence-weighted centroid, and its score was the maximum confidence. RetinaNet inference used a sliding window (Online Resource 1).

A candidate hit a reference nodule when its center lay within the nodule radius (half the mean diameter), as in LUNA16 [32]. Candidates inside an irrelevant finding only were dropped. All other unmatched candidates were false positives. A nodule's score was the maximum score of its hits.

For each run *r*, the operating threshold $\tau_r$ gave 1 false positive per scan on the LIDC-IDRI validation set. Let $f_{(1)} \ge f_{(2)} \ge \dots$ be the validation false-positive scores and $N_{\mathrm{val}} = 89$ the number of validation scans. Then

$$\tau_r = f_{(N_{\mathrm{val}}+1)}, \qquad \text{nodule } i \text{ detected by run } r \iff s_{i,r} > \tau_r. \tag{3}$$

The threshold was applied unchanged to both test sets. On NLST501, false positives per scan were counted over the 492 series, all of which held at least one nodule mark. This rate therefore describes nodule-bearing scans and is not a screening-population rate.

### Endpoints

For arm *A*, nodule *i* received a detection fraction averaged over the three YOLO11n seeds:

$$d_i^{A} = \frac{1}{3}\sum_{r \in \{0,1,2\}} \mathbb{1}\!\left[s_{i,r}^{A} > \tau_r^{A}\right], \qquad \mathrm{Sens}_A(S) = \frac{1}{|S|}\sum_{i \in S} d_i^{A}. \tag{4}$$

The **primary endpoint** was the subsolid sensitivity difference on NLST501,

$$\Delta = \mathrm{Sens}_{A1}(S_{\mathrm{sub}}) - \mathrm{Sens}_{A0}(S_{\mathrm{sub}}). \tag{5}$$

The **key secondary endpoint (H2)** was the same difference for solid nodules. A1 was non-inferior if the lower bound of the 95% confidence interval (CI) exceeded −0.03 (−3 percentage points [pp]). The protocol set this margin a priori, without a formal derivation. **The primary hypothesis (H1) was supported only if the lower bound of Δ was above 0 and H2 held.**

Secondary endpoints (95% CIs, not used for claims) were the A2 and A3 contrasts and the same contrasts on the LIDC-IDRI test set. They also included type and size subgroups (3 to < 6, 6 to < 10, 10 to < 20 and ≥ 20 mm) and the YOLO26n and RetinaNet replications. Further secondary endpoints were the competition performance metric (CPM; mean sensitivity at 1/8 to 8 false positives per scan) [32], a size-adjusted logistic model and the learned A1 transfer functions. A last analysis kept only nodules on whose type (subsolid or solid) at least 75% of readers agreed. Model size, computation, training time and inference time per scan (20 NLST501 scans, one controlled run) were descriptive.

### Vessel and pleural context (Amendment 2, descriptive)

We asked whether any A1 effect depended on the nodule surroundings. Multiscale Frangi vesselness [33] was computed with scikit-image 0.23.2 [34] in a 48-mm cube around each NLST501 reference nodule and each false positive. Its settings were fixed before any detector output existed (Online Resource 1). Vessel contact was the maximum vesselness in a shell from *R* to *R* + 3 mm, where *R* was half the mean diameter. Pleural contact meant a lung-mask boundary within *R* + 2 mm. A false positive was tubular when its center vesselness was at least the median vesselness at reference-nodule centers.

### Statistics

CIs came from 10,000 participant-level paired bootstrap resamples (seed 15). Each resample drew participants with replacement and kept all their scans and nodules. The same resamples served every arm and contrast within a test set. With $m_p^{(b)}$ the number of times participant *p* appears in resample *b*, and *p*(*i*) the participant of nodule *i*,

$$\Delta^{(b)} = \frac{\sum_{i \in S_{\mathrm{sub}}} m_{p(i)}^{(b)} \left(d_i^{A1} - d_i^{A0}\right)}{\sum_{i \in S_{\mathrm{sub}}} m_{p(i)}^{(b)}}, \qquad \mathrm{CI}_{95\%} = \left[\, Q_{0.025}\!\left(\Delta^{(b)}\right),\ Q_{0.975}\!\left(\Delta^{(b)}\right) \right]. \tag{6}$$

The CIs treat the trained models as fixed, so they do not include variance between training seeds. For CPM, every free-response receiver operating characteristic (FROC) threshold was recomputed within each resample. The size-adjusted model was a logistic generalized estimating equation (GEE) [35], fitted in statsmodels 0.15.0 [36]. It modeled detection on arm × subsolid plus log diameter, with A0 and solid nodules as reference levels. Participants were clusters, with one row per nodule, arm and seed. The working correlation was exchangeable, or independence when the exchangeable fit did not converge to finite values. One primary hypothesis was tested, so no multiplicity correction was applied. Differences were computed from unrounded values, so they can differ by 0.1 pp from the difference of the rounded sensitivities.

**Post hoc analyses.** We ran descriptive analyses that the protocol did not specify, on the saved detector outputs only. (i) Matched false-positive rates: per run, the threshold gave exactly 1.0 or 0.5 false positives per scan on NLST501. These thresholds were tuned on the test set. (ii) Per-seed A1 − A0 differences and their between-seed standard deviation (SD). (iii) Alternative type labels (see Deviations). (iv) Vessel contact (per SD) in a logistic GEE with log diameter and type. (v) Subsolid-only CPM, with sensitivity over subsolid nodules and false positives over all scans. We also min–max normalized the learned A1 functions.

### Deviations and operational notes

**Nodule-type rule.** The NLST501 type file was generated and committed before training (commit 3f852fc). Its recovered generating script reproduces the locked file byte for byte. The code assigns a median of exactly 1.5 to part-solid, whereas the protocol text calls it nonsolid. This affected 58 reference nodules. It moves nodules only between nonsolid and part-solid, so the subsolid set and the primary endpoint are unchanged.

**Type linkage check.** For the high-agreement analysis, we rebuilt the per-reader ratings with a stricter linkage (series, exact voxel volume and one rating per reader). The rebuilt median matched the locked median for 1,424 of 1,612 reference nodules. For 82 nodules, it moved the nodule across the subsolid/solid boundary, and the 2 nodules of unknown type received a type. We kept the locked type for every prespecified endpoint.

**Resumed runs.** A memory guard on the shared workstation stopped two runs. YOLO11n A0 seed 0 continued from epoch 71; its best checkpoint (epoch 56) predates the stop. YOLO11n A1 seed 0 continued from epoch 31. All model tensors were restored, but the random-number state was not. Its evaluated checkpoint (epoch 42) comes from the resumed part.

**Other choices.** Some details were not specified in the protocol: the Amendment 2 grid and lung mask, the solid-tissue band of the transfer-function plot and the set of GEE fits. They were fixed before the outcome analysis (Online Resource 1).

## Results

### Data and operating points

Table 1 summarizes the data. At the validation threshold, NLST501 false positives per scan averaged 0.86 for A0, 0.83 for A1, 1.00 for A2 and 0.96 for A3 (Online Resource 1, Table S1). For RetinaNet, it was 0.67 for A0 and 0.84 for A1. The arms thus ran at slightly different false-positive rates.

### Primary endpoint and H2

On NLST501, subsolid sensitivity was 35.0% (95% CI 30.7 to 39.4) with A1 and 36.3% (31.7 to 40.9) with A0 (Table 2). The A1 − A0 difference was −1.3 pp (95% CI −3.5 to +0.9; n = 456). The lower bound was not above 0, so the primary criterion was not met.

Solid sensitivity was 52.5% with A1 and 51.3% with A0. The difference was +1.1 pp (95% CI −0.2 to +2.4; n = 1,154). In this seed-averaged prespecified analysis, the lower bound was above −3 pp, so A1 met solid non-inferiority. Per-seed differences varied (SD 2.27 pp; see Post hoc analyses), and non-inferiority was not shown in the YOLO26n replication. Because the primary criterion failed, **H1 was not supported**.

### Secondary analyses on NLST501

Table 3 lists all contrasts. A2 gave the highest subsolid sensitivity (37.5%) and the highest false-positive rate. It exceeded A1 (+2.5 pp; 95% CI +0.7 to +4.2), but its difference from A0 included zero. A3 did not differ from A0 or A2. By type, the A1 − A0 difference was −3.7 pp for nonsolid (n = 91) and −0.7 pp for part-solid nodules (n = 365); both CIs included zero. All subsolid size bins also included zero (Online Resource 1, Table S2). For subsolid nodules of 6 mm or more, the difference was −2.0 pp at 6 to < 10 mm (n = 131). It was −0.7 pp at 10 to < 20 mm (n = 50) and +10.4 pp at ≥ 20 mm (n = 16). As a secondary estimate, solid nodules of 10 to < 20 mm favored A1 (+5.4 pp; 95% CI +2.9 to +8.0; n = 141).

Over the whole FROC curve (Fig. 2), CPM was 0.484 for A1 and 0.475 for A0 (difference +0.010; 95% CI +0.000 to +0.019). A2 had a lower CPM than both A0 and A1. In nodules with high reader agreement on type (319 subsolid, 783 solid), the subsolid difference favored A0 (−2.4 pp; 95% CI −4.7 to −0.1).

The size-adjusted model used 9,660 rows from 457 participants (Online Resource 1, Table S3). In the reference arm A0, subsolid type lowered the odds of detection (odds ratio [OR] 0.629 versus solid; 95% CI 0.460 to 0.860). The A1 × subsolid interaction was 0.888 (95% CI 0.783 to 1.006; p = 0.063). After size adjustment, there was no evidence that A1 helped subsolid nodules.

### LIDC-IDRI test set and replications

On the LIDC-IDRI test set, A0 detected 73.2% of subsolid and 85.9% of solid nodules (Online Resource 1, Table S4). The A1 − A0 difference was −4.6 pp (95% CI −11.5 to +1.2; n = 36) for subsolid and −2.0 pp (−3.7 to −0.3; n = 237) for all nodules. With RetinaNet on NLST501, it was +0.4 pp (95% CI −2.5 to +3.4), and RetinaNet CPM was lower with A1 (−0.011; 95% CI −0.022 to −0.002).

In the prespecified YOLO26n replication (seed 0) on NLST501, subsolid sensitivity was 34.6% with A1 and 38.2% with A0 (Table 2). The A1 − A0 difference was −3.5 pp (95% CI −7.0 to +0.0; n = 456). Solid sensitivity was 50.3% versus 52.1% (−1.8 pp; 95% CI −3.9 to +0.2; n = 1,154), so solid non-inferiority was not shown. All-nodule sensitivity was lower with A1 (−2.3 pp; −4.1 to −0.5; n = 1,612). As a secondary estimate, the nonsolid difference was −7.7 pp (−14.6 to −1.9; n = 91). CPM was 0.460 with A1 and 0.476 with A0 (−0.017; 95% CI −0.031 to +0.001), at 0.85 and 0.89 false positives per scan.

### Learned transfer functions

All A1 runs learned similar transfer functions (Fig. 3; raw weights in Online Resource 1, Table S5). The main change was a global gain: the output range grew about 12-fold for YOLO11n (mean over seeds 11.9), 7.4-fold for YOLO26n and 3.4-fold for RetinaNet. In every YOLO11n seed and in YOLO26n, the weight of the 50 to 225 HU window became negative. This created a dip above soft-tissue attenuation. After post hoc min–max normalization, the −800 to −300 HU band spanned 0.44 to 0.45 of the output range in every run. The linear window gives 0.357 (Online Resource 1, Fig. S1).

### Vessel and pleural context

A0 subsolid sensitivity rose with vessel contact: 19.7%, 34.0% and 55.3% across tertiles (Fig. 4a; Online Resource 1, Table S6). It was 28.7% with pleural contact and 40.4% without. The A1 − A0 difference was close to zero in every stratum. Fig. 5 shows example detections. The tubular share of false positives was similar for A0 (42.0%; 95% CI 28.6 to 53.9) and A1 (43.2%; 95% CI 31.2 to 54.3) (Fig. 4b). These CIs are wide because false positives clustered in a few scans (Online Resource 1).

### Post hoc analyses

At a test-set-matched rate of 1.0 false positive per scan, the A1 − A0 subsolid difference was −0.3 pp (95% CI −2.1 to +1.7). At 0.5, it was +2.1 pp (+0.3 to +3.9). The A2 advantage over A1 disappeared at matched rates (−0.9 and −4.5 pp). For RetinaNet, A1 − A0 was +0.2 and −2.6 pp (Online Resource 1, Table S7).

Per seed, the primary difference was −2.2, +0.0 and −1.8 pp (between-seed SD 1.16 pp). The H2 difference was −0.4, +3.7 and +0.1 pp (SD 2.27 pp).

Under the written type rule (149 nonsolid, 307 part-solid), both subgroup CIs included zero. With the rebuilt labels, the primary difference was −2.2 pp (−4.4 to +0.1; n = 437), and the seed-averaged H2 lower bound stayed above −3 pp.

Over the whole FROC curve for subsolid nodules only, CPM was 0.388 for A1 and 0.381 for A0 (+0.006; 95% CI −0.009 to +0.019). For RetinaNet, it was 0.397 and 0.401 (−0.004; 95% CI −0.017 to +0.008).

Vessel contact correlated with diameter (Spearman ρ = 0.57). After adjustment for log diameter and type, vessel contact was not associated with detection. The OR per SD was 1.10 (95% CI 0.88 to 1.37) for A0 and 1.04 (0.84 to 1.29) for A1.

### Model cost

A1 added 9 trainable parameters to the 2,604,883 of the A0 detector, and A2 added 75 (Table 4). Computation was 4.11 giga floating-point operations (GFLOPs) per 512 × 512 slice stack for A0 and A1. YOLO26n had 2,533,886 parameters and 3.73 GFLOPs. YOLO11n runs stopped early after 58 to 86 epochs. The median inference time per scan was 3.8 s for YOLO11n A1, 4.0 s for A0, and 26.1 s and 20.3 s for RetinaNet A1 and A0.

## Discussion

In this prespecified study, a learnable intensity transfer function did not raise the subsolid sensitivity of a lightweight 2.5D detector on external screening CT. The primary difference was −1.3 pp (95% CI −3.5 to +0.9). Superiority was not shown, and the CI excludes seed variance. Solid non-inferiority held only in the seed-averaged YOLO11n analysis. The size-adjusted model and both replications also showed no subsolid gain. With YOLO26n, the subsolid and all-nodule estimates favored A0, and solid non-inferiority was not shown.

Secondary results pointed in both directions. CPM on NLST501 was slightly higher with A1, and so was solid sensitivity at 10 to < 20 mm. However, the subsolid-only CPM difference included zero, and A1 was worse in high-agreement subsolid nodules and for all LIDC-IDRI test nodules. Together they show no consistent benefit.

The result depends on the operating point. At a matched 1.0 false positive per scan, the subsolid difference stayed near zero; at 0.5, A1 was higher by 2.1 pp. These post hoc thresholds were tuned on the test set and do not change the primary result. A small gain at a stricter operating point would need a new prespecified test.

In practice, A1 mainly applied a 12-fold global gain, which rescales the input of the pretrained first layer, and only modestly stretched the ground-glass band. A0 already gave about 2,000 levels over the lung window. LIDC-IDRI also holds few subsolid nodules (140 of 834 training nodules), and a better input encoding cannot replace missing training examples.

Unadjusted subsolid sensitivity rose with vessel contact, but this gradient reflected nodule size. Tubular false positives were also similar across arms. Vessel suppression has been studied as a reading aid for lung nodules [16, 37]. Our data, however, do not show that vessel contact drives the misses of this detector.

The freer mixing arm (A2) exceeded A1 at the validation threshold but had the most false positives. At matched rates its advantage disappeared, and its CPM was lower, so the A2 result likely reflects its operating point. Hand-picked windows (A3) gave no benefit either.

Our data show the known subsolid gap [14-17]: A0 detected 36.3% of subsolid and 51.3% of solid NLST501 nodules. Subsolid sensitivity fell from 73.2% on the LIDC-IDRI test set, a shift common when models meet new data [38, 39]. The broad NLST501 reference standard (2 readers, small nodules) also lowers absolute sensitivity. Learnable window layers helped in other CT tasks [19-21] but did not close the subsolid gap for this detector. More subsolid training examples, context-aware detection and hybrid reading with radiologists [13] may be more promising.

This study has several limitations. The training set held few subsolid nodules, and the LIDC-IDRI test set held only 36. Small nodules were also rare in training: 67 of 834 training nodules measured 3 to < 6 mm, versus 855 of 1,612 NLST501 nodules. Nodule type on NLST501 rests on reader ratings with low agreement (mean Krippendorff's alpha 0.228 across 3-level criteria [23]). The high-agreement analysis, however, also showed no gain. The locked type file departed from the written rule for a median of exactly 1.5, which changes only the nonsolid and part-solid subgroups. We did not test a true 8-bit lung-window arm, so quantization loss itself was not examined. Nor did we test a bounded A1 or a gain-only control, so the A1 effect mixes contrast allocation with a change in input scale. Only three seeds were trained per arm, and the bootstrap CIs do not include between-seed variance. The YOLO26n and RetinaNet replications used one seed each, and RetinaNet used its final weights without checkpoint selection. We did not test an established external nodule detector, and other architectures or larger models may respond differently. One A1 run was resumed without its random-number state. The matched false-positive analyses were post hoc. The study used retrospective public data only and did not measure effects on radiologists or participant outcomes.

### Conclusion

In this prespecified study, a learnable intensity transfer function gave no evidence of improved subsolid nodule sensitivity for a YOLO11n detector on external screening CT at the prespecified operating point. The subsolid difference was −1.3 pp (95% CI −3.5 to +0.9), and H1 was not supported. Solid non-inferiority held in the seed-averaged YOLO11n analysis, but it varied between seeds and was not shown with YOLO26n. Other strategies may be needed to close the subsolid detection gap.

---

## Declarations

**Funding:** No funding was received for conducting this study.

**Competing interests:** The authors have no competing interests to declare that are relevant to the content of this article.

**Ethics approval:** This study used only public, de-identified datasets (LIDC-IDRI and LIDC-annot-NLST501) from The Cancer Imaging Archive. The original collections were approved by the institutional review boards of the contributing institutions. Under the data-use terms, no additional ethics review was required for this secondary analysis. The study was performed in accordance with the Declaration of Helsinki.

**Informed consent:** Not applicable; only public de-identified data were used. Consent to participate and consent to publish were not required for this secondary analysis of de-identified public data. No identifiable images are shown.

**Data availability:** LIDC-IDRI (doi: 10.7937/K9/TCIA.2015.LO9QL9SX) and LIDC-annot-NLST501 (doi: 10.7937/Y2DX-E334; CC BY 4.0 license) are available from The Cancer Imaging Archive. Per-nodule result files are in the code repository.

**Code availability:** The protocol, amendments, code and result files, with the full commit history, are in a GitHub repository that is made public at submission (https://github.com/2612108/jjr-learnable-window-subsolid).

**Authors' contributions:** Quang-Tuyen Lai: Conceptualization, Methodology, Software, Formal analysis, Investigation, Data curation, Visualization, Writing – original draft. Thanh-Nghia Nguyen: Conceptualization, Supervision, Validation, Writing – review & editing.

**Use of AI tools:** During this work, the authors used Claude Opus 5.5 (Anthropic) to write and check analysis code, run the analyses and draft the text (see Materials and methods). They verified its outputs by code review, by rerunning the analyses and by checking every number against the result files. They take full responsibility for the content.

---

## References

1. National Lung Screening Trial Research Team. Reduced lung-cancer mortality with low-dose computed tomographic screening. N Engl J Med. 2011;365:395–409. doi: 10.1056/nejmoa1102873.
2. Ashizawa K, Maruyama Y, Kobayashi T, Kondo T, Nakagawa T, Hatakeyama M, et al. Guidelines for the management of pulmonary nodules detected by low-dose CT lung cancer screening 6th edition: compiled by the Japanese Society of CT Screening. Jpn J Radiol. 2025;43:333–46. doi: 10.1007/s11604-024-01695-0.
3. MacMahon H, Naidich DP, Goo JM, Lee KS, Leung ANC, Mayo JR, et al. Guidelines for management of incidental pulmonary nodules detected on CT images: from the Fleischner Society 2017. Radiology. 2017;284:228–43. doi: 10.1148/radiol.2017161659.
4. Naidich DP, Bankier AA, MacMahon H, Schaefer-Prokop CM, Pistolesi M, Goo JM, et al. Recommendations for the management of subsolid pulmonary nodules detected at CT: a statement from the Fleischner Society. Radiology. 2013;266:304–17. doi: 10.1148/radiol.12120628.
5. Travis WD, Brambilla E, Noguchi M, Nicholson AG, Geisinger KR, Yatabe Y, et al. International Association for the Study of Lung Cancer/American Thoracic Society/European Respiratory Society international multidisciplinary classification of lung adenocarcinoma. J Thorac Oncol. 2011;6:244–85. doi: 10.1097/jto.0b013e318206a221.
6. Hammer MM, Palazzo LL, Kong CY, Hunsaker AR. Cancer risk in subsolid nodules in the National Lung Screening Trial. Radiology. 2019;293:441–8. doi: 10.1148/radiol.2019190905.
7. Chassagnon G, De Margerie-Mellon C, Vakalopoulou M, Marini R, Hoang-Thi TN, Revel MP, et al. Artificial intelligence in lung cancer: current applications and perspectives. Jpn J Radiol. 2023;41:235–44. doi: 10.1007/s11604-022-01359-x.
8. Ardila D, Kiraly AP, Bharadwaj S, Choi B, Reicher JJ, Peng L, et al. End-to-end lung cancer screening with three-dimensional deep learning on low-dose chest computed tomography. Nat Med. 2019;25:954–61. doi: 10.1038/s41591-019-0447-x.
9. Fukumoto W, Yamashita Y, Kawashita I, Higaki T, Sakahara A, Nakamura Y, et al. External validation of the performance of commercially available deep-learning-based lung nodule detection on low-dose CT images for lung cancer screening in Japan. Jpn J Radiol. 2025;43:634–40. doi: 10.1007/s11604-024-01704-2.
10. Kozuka T, Matsukubo Y, Kadoba T, Oda T, Suzuki A, Hyodo T, et al. Efficiency of a computer-aided diagnosis (CAD) system with deep learning in detection of pulmonary nodules on 1-mm-thick images of computed tomography. Jpn J Radiol. 2020;38:1052–61. doi: 10.1007/s11604-020-01009-0.
11. Higashibori H, Fukumoto W, Kusuda S, Yokomachi K, Mitani H, Nakamura Y, et al. Performance of a deep-learning-based lung nodule detection system using 0.25-mm thick ultra-high-resolution CT images. Jpn J Radiol. 2025;43:1842–8. doi: 10.1007/s11604-025-01828-z.
12. Tsuchiya N, Kobayashi S, Nakachi R, Tomori Y, Yogi A, Iida G, et al. Application of a pulmonary nodule detection program using AI technology to ultra-low-dose CT: differences in detection ability among various image reconstruction methods. Jpn J Radiol. 2025;43:1303–12. doi: 10.1007/s11604-025-01781-x.
13. Watanabe H, Morisaka H, Aoyagi K, Tozuka R, Wumu T, Ii T, et al. Diagnostic performance of commercial AI systems versus participating radiologists for pulmonary nodule detection in routine clinical practice. Jpn J Radiol. 2026;44:1779–90. doi: 10.1007/s11604-026-02029-y.
14. Jacobs C, van Rikxoort EM, Twellmann T, Scholten ET, de Jong PA, Kuhnigk JM, et al. Automatic detection of subsolid pulmonary nodules in thoracic computed tomography images. Med Image Anal. 2014;18:374–84. doi: 10.1016/j.media.2013.12.001.
15. Benzakoun J, Bommart S, Coste J, Chassagnon G, Lederlin M, Boussouar S, et al. Computer-aided diagnosis (CAD) of subsolid nodules: evaluation of a commercial CAD system. Eur J Radiol. 2016;85:1728–34. doi: 10.1016/j.ejrad.2016.07.011.
16. Yoshida K, Takamatsu A, Toshima F, Kozaka K, Kitagawa T, Kobayashi T, et al. Computer-aided detection of subsolid nodules on chest computed tomography: assessment of visualization on vessel-suppressed images. J Comput Assist Tomogr. 2023;47:412–7. doi: 10.1097/rct.0000000000001444.
17. Silva M, Schaefer-Prokop CM, Jacobs C, Capretti G, Ciompi F, van Ginneken B, et al. Detection of subsolid nodules in lung cancer screening: complementary sensitivity of visual reading and computer-aided diagnosis. Invest Radiol. 2018;53:441–9. doi: 10.1097/rli.0000000000000464.
18. Hansell DM, Bankier AA, MacMahon H, McLoud TC, Müller NL, Remy J. Fleischner Society: glossary of terms for thoracic imaging. Radiology. 2008;246:697–722. doi: 10.1148/radiol.2462070712.
19. Lee H, Yune S, Mansouri M, Kim M, Tajmir SH, Guerrier CE, et al. An explainable deep-learning algorithm for the detection of acute intracranial haemorrhage from small datasets. Nat Biomed Eng. 2019;3:173–82. doi: 10.1038/s41551-018-0324-9.
20. Karki M, Cho J, Lee E, Hahm MH, Yoon SY, Kim M, et al. CT window trainable neural network for improving intracranial hemorrhage detection by combining multiple settings. Artif Intell Med. 2020;106:101850. doi: 10.1016/j.artmed.2020.101850.
21. Zhang Y, Chen M, Zhang Z. Interpretable auto window setting for deep-learning-based CT analysis. Comput Biol Med. 2025;197:110994. doi: 10.1016/j.compbiomed.2025.110994.
22. Armato SG 3rd, McLennan G, Bidaut L, McNitt-Gray MF, Meyer CR, Reeves AP, et al. The Lung Image Database Consortium (LIDC) and Image Database Resource Initiative (IDRI): a completed reference database of lung nodules on CT scans. Med Phys. 2011;38:915–31. doi: 10.1118/1.3528204.
23. Renoust B, Baudot P, Voyton CM, Chikbouni D, Foriel T, Haddou Y, et al. LIDC-IDRI-like multi-reader annotations of lung nodules on NLST CT scans (LIDC-annot-NLST501) [dataset]. The Cancer Imaging Archive. 2026. doi: 10.7937/Y2DX-E334.
24. Tejani AS, Klontzas ME, Gatti AA, Mongan JT, Moy L, Park SH, et al. Checklist for Artificial Intelligence in Medical Imaging (CLAIM): 2024 update. Radiol Artif Intell. 2024;6:e240300. doi: 10.1148/ryai.240300.
25. Collins GS, Moons KGM, Dhiman P, Riley RD, Beam AL, Van Calster B, et al. TRIPOD+AI statement: updated guidance for reporting clinical prediction models that use regression or machine learning methods. BMJ. 2024;385:e078378. doi: 10.1136/bmj-2023-078378.
26. Armato SG 3rd, McLennan G, Bidaut L, McNitt-Gray MF, Meyer CR, Reeves AP, et al. Data from LIDC-IDRI [dataset]. The Cancer Imaging Archive. 2015. doi: 10.7937/K9/TCIA.2015.LO9QL9SX.
27. Clark K, Vendt B, Smith K, Freymann J, Kirby J, Koppel P, et al. The Cancer Imaging Archive (TCIA): maintaining and operating a public information repository. J Digit Imaging. 2013;26:1045–57. doi: 10.1007/s10278-013-9622-7.
28. Jocher G, Qiu J, Chaurasia A. Ultralytics YOLO, version 8.4.231 [software]. Zenodo. 2026. doi: 10.5281/zenodo.24988863.
29. Lin TY, Goyal P, Girshick R, He K, Dollár P. Focal loss for dense object detection. IEEE Trans Pattern Anal Mach Intell. 2020;42:318–27. doi: 10.1109/tpami.2018.2858826.
30. He K, Zhang X, Ren S, Sun J. Deep residual learning for image recognition. In: Proceedings of the IEEE Conference on Computer Vision and Pattern Recognition (CVPR); 2016. pp. 770–8. doi: 10.1109/cvpr.2016.90.
31. Lin TY, Dollár P, Girshick R, He K, Hariharan B, Belongie S. Feature pyramid networks for object detection. In: Proceedings of the IEEE Conference on Computer Vision and Pattern Recognition (CVPR); 2017. pp. 936–44. doi: 10.1109/cvpr.2017.106.
32. Setio AAA, Traverso A, de Bel T, Berens MSN, van den Bogaard C, Cerello P, et al. Validation, comparison, and combination of algorithms for automatic detection of pulmonary nodules in computed tomography images: the LUNA16 challenge. Med Image Anal. 2017;42:1–13. doi: 10.1016/j.media.2017.06.015.
33. Frangi AF, Niessen WJ, Vincken KL, Viergever MA. Multiscale vessel enhancement filtering. In: Wells WM, Colchester A, Delp S, editors. Medical Image Computing and Computer-Assisted Intervention – MICCAI'98. Lecture Notes in Computer Science, vol 1496. Berlin: Springer; 1998. pp. 130–7. doi: 10.1007/bfb0056195.
34. van der Walt S, Schönberger JL, Nunez-Iglesias J, Boulogne F, Warner JD, Yager N, et al. scikit-image: image processing in Python. PeerJ. 2014;2:e453. doi: 10.7717/peerj.453.
35. Liang KY, Zeger SL. Longitudinal data analysis using generalized linear models. Biometrika. 1986;73:13–22. doi: 10.1093/biomet/73.1.13.
36. Seabold S, Perktold J. Statsmodels: econometric and statistical modeling with Python. In: Proceedings of the 9th Python in Science Conference (SciPy 2010); 2010. pp. 92–6. doi: 10.25080/majora-92bf1922-011.
37. Takaishi T, Ozawa Y, Bando Y, Yamamoto A, Okochi S, Suzuki H, et al. Incorporation of a computer-aided vessel-suppression system to detect lung nodules in CT images: effect on sensitivity and reading time in routine clinical settings. Jpn J Radiol. 2021;39:159–64. doi: 10.1007/s11604-020-01043-y.
38. Zech JR, Badgeley MA, Liu M, Costa AB, Titano JJ, Oermann EK. Variable generalization performance of a deep learning model to detect pneumonia in chest radiographs: a cross-sectional study. PLoS Med. 2018;15:e1002683. doi: 10.1371/journal.pmed.1002683.
39. Varoquaux G, Cheplygina V. Machine learning for medical imaging: methodological failures and recommendations for the future. NPJ Digit Med. 2022;5:48. doi: 10.1038/s41746-022-00592-y.
---

## Proposed figures (with file mapping; captions follow JJR: bold "Fig. n", no full stop at the end; final files Fig1.eps/.tif etc.)

- **Fig. 1. Study workflow.** File: `manuscript/figs/Figure_1.pdf` / `.png` (drawn by `src/fig_workflow.py`; exists). Caption: **Fig. 1** Study workflow. (a) Three 1-mm CT slices (z − 2, z, z + 2 mm) in Hounsfield units (HU); inset, a ground-glass nodule. (b) Each slice is split into eight contiguous 175-HU windows; the mean of the eight channels equals the usual lung window, and the shaded band marks the ground-glass range. (c) Four front-end arms map the bank to the detector input. A0, fixed lung window (baseline); A1, learnable piecewise-linear transfer function (8 weights + 1 bias); A2, free 24-to-3 mixing; A3, three fixed windows with learnable 9-to-3 mixing. (d) The detector is unchanged (YOLO11n, three seeds; replications with YOLO26n and a 3D RetinaNet for A0 and A1). (e) Whole-scan detection; the threshold for 1 false positive per scan is set on LIDC-IDRI validation and frozen for the test sets. (f) The primary endpoint is the paired A1 − A0 subsolid sensitivity difference on NLST501, with solid non-inferiority as a safety condition. The confidence intervals (CIs) come from 10,000 participant-level bootstrap resamples; n, number of reference nodules Note: CT thumbnails are from LIDC-IDRI development slices; the panel-f example crops were checked on 18/12 and all come from the LIDC training split (LIDC-IDRI-0016, -0187, -0636).
- **Fig. 2. FROC curves.** File: `results/figures/froc_per_arm.pdf` / `.png`. Caption: **Fig. 2** Free-response receiver operating characteristic curves for all reference nodules on (a) NLST501 and (b) the LIDC-IDRI test set. YOLO11n curves average three seeds; YOLO26n and 3D RetinaNet curves are seed 0. The dash-dot vertical line marks 1 false positive per scan. CPM, competition performance metric (mean sensitivity at 1/8 to 8 false positives per scan)
- **Fig. 3. Learned transfer functions.** File: `results/figures/a1_transfer_functions.pdf` / `.png`. Caption: **Fig. 3** Learned A1 intensity transfer functions (adapter output versus CT number) for the three YOLO11n seeds, YOLO26n seed 0 and 3D RetinaNet seed 0. The black line is the fixed lung window (A0), which is also the A1 starting point. The output range of A1 is about 12 times that of A0 for YOLO11n, 7.4 times for YOLO26n and 3.4 times for the 3D RetinaNet. Range-normalized curves are in Online Resource 1, Fig. S1. Shaded bands: ground glass, −800 to −300 HU; solid soft tissue, −100 to 100 HU
- **Fig. 4. Vessel and pleural context (Amendment 2).** File: `results/figures/amend2.pdf` / `.png`. Caption: **Fig. 4** (a) A1 − A0 subsolid sensitivity difference on NLST501 (YOLO11n, seeds averaged) overall, by tertile of vessel contact and by pleural contact. Vessel contact is the maximum Frangi vesselness in a shell from *R* to *R* + 3 mm, where *R* is the nodule radius. Markers are estimates, and bars are participant-level bootstrap 95% confidence intervals (CIs); n, number of subsolid nodules. (b) Share of false positives at the operating point whose center is tubular (vesselness at least the median at reference-nodule centers), per arm. Error bars are 95% CIs, and numbers above bars give tubular/all false positives
- **Fig. 5. Example detections.** File: `results/figures/Fig5_examples.pdf` / `.png` (drawn by `src/fig_examples.py` from the saved candidate files; no new inference). Caption: **Fig. 5** Example detections of subsolid reference nodules on NLST501 with YOLO11n seed 0, at the threshold set for 1 false positive per scan on LIDC-IDRI validation. Each panel is an axial 60-mm crop through the nodule center in the lung window (−1000 to 400 HU). (a) Nonsolid and (b) part-solid nodules detected by both A0 and A1. (c) Nonsolid and (d) part-solid nodules missed by both arms. (e) Part-solid nodule detected by A0 only. (f) Nonsolid nodule detected by A1 only. Dashed circle, reference nodule; square, A0 candidate above the threshold; diamond, A1 candidate above the threshold; scale bar, 10 mm. Cases were chosen by a fixed rule: in each detection pattern, the nodule whose diameter was closest to the median subsolid diameter, one nodule per participant. Images from LIDC-annot-NLST501 [23], The Cancer Imaging Archive, CC BY 4.0
- **Optional Fig. 6. Forest plot of all NLST501 contrasts. TO MAKE.** From `analysis.json` (`contrasts.nlst501`, `high_agreement`).

## Proposed tables

- **Table 1. Data characteristics.** LIDC-IDRI training/validation/test scans (629/89/179) and reference nodules (834/121/237) with type counts; NLST501 series (492), participants with ≥ 1 reference nodule (457), reference nodules (1,612) by type (solid 1,154; part-solid 365; nonsolid 91; unknown 2) and by size bin. *Source: `analysis.json` → `data`; LIDC training counts from `~/paper13/data/meta` (not in the results files; see report). Size-bin counts per type: from `subgroups` n values.*
- **Table 2. Sensitivity at the operating point on NLST501, by arm and nodule type, with 95% CIs.** *Source: analysis.json → sensitivity_at_op.nlst501 (YOLO26n rows added 19/12).*
- **Table 3. Paired contrasts on NLST501 (subsolid, solid, all), including the primary endpoint and H2 in bold, the high-agreement analysis and CPM differences.** *Source: analysis_summary.md "Contrasts, nlst501", "CPM, nlst501", "High reader agreement". YOLO26n A1 − A0 row added 19/12.*
- **Table 4. Model size, computation and training time.** Parameters, adapter parameters, GFLOPs, epochs or iterations, median seconds per epoch (or per 1,000 iterations), inference time per scan (seed 0, median and IQR). *Source: analysis.json → descriptive (YOLO26n rows and inference times added 19/12 from results/timing.json).*
- **Online Resource 1, Table S1.** Operating thresholds and realized false positives per scan per run.
- **Online Resource 1, Table S2.** Subgroup differences (type and size) on NLST501 and LIDC test.
- **Online Resource 1, Table S3.** Generalized estimating equation estimates (both test sets, A0–A1 and all four arms).
- **Online Resource 1, Table S4.** LIDC test set sensitivities, contrasts and CPM.
- **Online Resource 1, Table S6.** Amendment 2 strata and tubular false-positive shares (source: results/amend2.json).
- **Online Resource 1, Table S5.** Raw learned A1 weights $w_k$ and bias b of Eq. (2) per run (from `analysis.json` → `transfer_functions_A1`; YOLO11n values are the EMA weights of the evaluated best.pt checkpoint; RetinaNet values are the final weights). The adapter had no separate optimizer setting: its 9 parameters were in the ultralytics weight group (plain SGD part of MuSGD, Nesterov momentum 0.9, initial learning rate 0.01, weight decay 0.0005 = 0.0005 × 32 × 2 / 64), with the detector's warm-up and learning-rate schedule (checked in ultralytics 8.4.231 `trainer.build_optimizer` and runs/*/args.yaml, 19/12).

  | Run | w1 (−1000 to −825 HU) | w2 (−825 to −650 HU) | w3 (−650 to −475 HU) | w4 (−475 to −300 HU) | w5 (−300 to −125 HU) | w6 (−125 to 50 HU) | w7 (50 to 225 HU) | w8 (225 to 400 HU) | b |
  |---|---|---|---|---|---|---|---|---|---|
  | YOLO11n seed 0 | 2.3047 | 2.1113 | 1.6094 | 2.1074 | 0.8745 | 2.6289 | −0.8716 | 1.5654 | −1.3994 |
  | YOLO11n seed 1 | 2.1309 | 2.0645 | 1.4141 | 2.0137 | 0.7822 | 2.6055 | −1.1826 | 1.6416 | −2.1895 |
  | YOLO11n seed 2 | 2.2500 | 2.0234 | 1.6592 | 1.9336 | 0.8970 | 2.4941 | −0.9541 | 1.4736 | −1.0615 |
  | 3D RetinaNet seed 0 | 0.6130 | 0.6282 | 0.4993 | 0.5159 | 0.4884 | −0.1139 | 0.3272 | 0.4831 | −1.0235 |
  | A0 (start of A1) | 0.1250 | 0.1250 | 0.1250 | 0.1250 | 0.1250 | 0.1250 | 0.1250 | 0.1250 | 0.0000 |
- **Online Resource 1, Table S7 (POST HOC).** Matched false-positive analyses at 1.0 and 0.5 FP/scan, per-seed differences, alternative type labels and the size-adjusted vessel model (from `results/posthoc_summary.md` / `posthoc.json`; label every row post hoc) Add the subsolid-only FROC/CPM per arm and A1 − A0 / A2 − A0 / A2 − A1 / A3 − A0 / RetinaNet A1 − A0 differences, NLST501 and LIDC test (from `results/posthoc_cpm_subsolid.json`, script `src/posthoc_cpm_subsolid.py`, 19/12).
- **Online Resource 1, Fig. S1 (POST HOC).** Range-normalized A1 transfer functions. File: `results/figures/posthoc_tf_normalised.png` / `.pdf`. Caption: **Fig. S1** Post hoc min–max normalized A1 transfer functions (YOLO11n seeds 0–2, YOLO26n seed 0 and 3D RetinaNet seed 0) and the linear lung window (A0). Values in parentheses give the share of the normalized output range that falls in the ground-glass band (−800 to −300 HU, shaded). It is 0.44 to 0.45 for A1 and 0.357 for the linear window. HU, Hounsfield units
- **Online Resource 1, text (methods moved from the main text for the word limit, revision 19/12).** Training boxes: a box on a 1-mm slice was the union of the reader contours within half a slice thickness. Linking: a box joined a track when its center lay within the larger box half-width, or within 3 mm, of the track's last box. 3D RetinaNet: three anchor shapes and an adaptive training sample selection matcher; randomly flipped patches of 128 × 128 × 64 voxels, about half centered near a reference nodule, in batches of 4 for 40,000 iterations; stochastic gradient descent with a one-cycle learning rate (maximum 0.01); trained from scratch with seed 0; final weights kept. RetinaNet inference: sliding window of 256 × 256 × 128 voxels with 25% overlap, score threshold 0.01, at most 300 detections per scan. Frangi settings (fixed before any detector output existed): bright ridges, scales of 1.0, 1.5, 2.0 and 2.5 voxels, α = β = 0.5, Hounsfield units (HU) clipped to −1000 to 300. Lung mask: HU < −400, two largest components, holes filled. Vesselness was never a model input. Forty-three of the 456 subsolid nodule centers lay outside the lung mask and counted as pleural contact. Other analysis choices: the protocol named no solid-tissue band for the transfer-function plot; we used −100 to 100 HU. The generalized estimating equation was fitted for A0 + A1 and for all four YOLO11n arms. False positives clustered in a few scans: pooled over seeds, the 5 scans with the most false positives held 26% (A0), 26% (A1), 24% (A2), 23% (A3), 28% (RetinaNet A0) and 25% (RetinaNet A1) of the false positives.
- **Online Resource 1, text (Amendment 2 implementation choices).** Frangi filtering ran on the stored grid (1 mm in z, native in-plane spacing). Shell and pleural distances were in millimeters. Cubes were truncated at the volume edge without padding. The lung mask was built on the whole volume. Air components touching the in-plane border were excluded before the two largest components were kept. Holes were filled slice by slice, because a 3D fill cannot close vessels that connect through the hilum. The tubular threshold used the median over all NLST501 reference nodules.

## Notes for the authors (not part of the manuscript)

- **Numbers not in the results files** (checked against their source, but please confirm):
  - 834 / 121 / 237 LIDC reference nodules per split, 140 subsolid training nodules (65 nonsolid + 75 part-solid), and 15,888 / 2,078 training / validation images: counted from `~/paper13/data/meta/nodules.csv` and `~/paper13/data/yolo/images/` (121 and 237 also appear in `analysis.json`).
  - 58 reference nodules with a median of exactly 1.5: counted from `results/nlst501_reader_type.csv`.
  - Best checkpoint of YOLO11n A1 seed 0 = epoch 42 (after the resume at epoch 31): from `runs/A1_11n_s0/results.csv`, with the ultralytics fitness 0.1 × mAP50 + 0.9 × mAP50-95. The same rule gives epoch 56 for A0 seed 0, which matches the protocol note.
  - Software versions (Python 3.12.3, PyTorch 2.15.0 / 2.11.0, scikit-image 0.23.2): read from the two virtual environments.
- **Linking rule:** the protocol calls the 3D linking "gap-tolerant". The reused code (`~/paper13/src/detect.py`, `link`) joins boxes only on consecutive 1-mm slices. The Methods describe the code as run. Please decide whether the protocol wording needs a note.
- **Overlap policy:** the data preparation, split, linking and scoring are reused from the unpublished YOLO-versions study (bài 13). JJR asks to disclose related submissions. Mention it in the cover letter, and keep the reused Methods text transparent.
- **Figures (done 18/12):** Figs 1-5 redrawn at 174 mm with Arial-compatible Liberation Sans 8-10 pt, panel letters a, b, ..., no in-figure titles; files out/Fig1-5 (.tif RGB 600 dpi, vector .pdf; .eps for Figs 2-5). Fig. 5 (example detections) added.
- **Online Resource 2:** built 19/12 as out/ESM_2.pdf by `manuscript/build_esm.py` (44 CLAIM 2024 items; item topics checked against the published article via PMC11304031, wording abbreviated; page numbers read from out/Manuscript_JJR.pdf).
- **Revision 19/12 (mock review, text only, no new training):**
  - Proposed repository: `https://github.com/2612108/jjr-learnable-window-subsolid` (private until submission; then replace `https://github.com/2612108/jjr-learnable-window-subsolid`).
  - 492 of 501 series: in `~/nlst/ann_raw.csv`, 501 series carry LIDC-annot-NLST501 SEG objects, but 9 have only whole-lung segments (no `finding_id` objects), so `~/nlst/fetch_ct.py` wrote no lesion rows and `~/paper13/src/prep_nlst501.py` never saw them (series_missing = 0). These 9 nodule-free scans were therefore also absent from false-positive counting. Please confirm this wording.
  - Optimizer: `optimizer=auto` in every args.yaml; the logs of all 12 YOLO11n runs print `MuSGD(lr=0.01, momentum=0.9)`. After the resume of A0 s0 and A1 s0 the log prints `MuSGD(lr=0.01, momentum=0.937)` (explicit optimizer on resume; the saved optimizer state is reloaded). Not mentioned in the text.
  - Ref 28 now cites the ultralytics 8.4.231 software release on Zenodo (doi 10.5281/zenodo.24988863, checked via the Zenodo API 18/12: title "Ultralytics YOLO", version v8.4.231, 2026-12-09, Jocher G, Qiu J, Chaurasia A). YOLO11 has no peer-reviewed paper.
  - Linkage check: analysis.json reports 82 nodules crossing the subsolid/solid boundary; posthoc.json reports 84, which adds the 2 locked "unknown" nodules that receive a type in the rebuild.
  - Commit times (UTC) from `git log`: 3f852fc 07:44:33, a3c3ea7 07:48:35, c2ab057 08:13:00; training code f17b010 08:30:39; first training attempt after 10:00 UTC (log file times).

- **Revision 19/12, second mock review (text and figures only; user decision: no new training or GPU runs):**
  - Title "did not improve" → "showed no evidence of improved"; the "excludes a gain larger than 0.9 pp" claim is now qualified (CI omits seed variance); −3 pp margin: Protocol_v1.md gives no rationale, so the text says it was set a priori without formal derivation.
  - New POST HOC subsolid-only CPM: `src/posthoc_cpm_subsolid.py` → `results/posthoc_cpm_subsolid.json` (reproduces every all-nodule per-run CPM of analysis.json; check = True for both test sets).
  - Series vs participants: the TCIA annotation table has 501 series from 501 distinct `pid`; `nlst501_refs.csv` has 492 series = 492 PatientID, so no participant has two time points and no nodule appears twice. The bootstrap unit (participant) is therefore the series here.
  - Adapter optimizer (checked in ultralytics 8.4.231 `build_optimizer`): A1 `w` (1-D) and `b` (name without "bias") fall in the "weight" group → plain SGD part of MuSGD, lr0 0.01, Nesterov momentum 0.9, weight decay 0.0005; no separate learning rate.
  - Refs renumbered by first citation (Ethics paragraph included): old 24→22, 27→23, 22→24, 23→25, 25→26, 26→27. `refs_verified.md` was renumbered to the current list on 19/12 (checked by DOI). Refs 2 and 9 now carry volume and pages (PubMed, 20/12).
  - Online Resource 1 tables renumbered by citation order: Table S5 = learned A1 weights (raw values listed above), Table S6 = Amendment 2 strata. Methods detail moved to Online Resource 1 text (box union, linking rule, RetinaNet training/inference, Frangi settings, lung mask, other analysis choices). Online Resource 1 was built on 19/12 as out/ESM_1.pdf (`manuscript/build_esm.py`).

- **Revision 19/12, third mock review (text and figures only; no training or GPU):**
  - Title shortened (21 words; "negative comparison"); running title, cover letter and ESM headers updated.
  - Solid non-inferiority qualified everywhere (seed-averaged YOLO11n only; per-seed SD 2.27 pp from posthoc.json; not shown with YOLO26n). All-nodule losses (LIDC test −2.0, YOLO26n −2.3), solid 10 to < 20 mm +5.4, YOLO26n nonsolid −7.7 and the subsolid ≥ 6 mm bins added from analysis.json (no new statistics). Discussion no longer says the upper bound makes a large gain unlikely.
  - Word count now includes headings (Introduction to end of Conclusion; each display equation = 1 word): 4,396; abstract 290 (after the 20/12 pre-submission audit: abbreviations defined at first use, citation ranges with a hyphen, reference list without DOIs where volume/pages exist, "3D RetinaNet" and "LIDC-IDRI" used throughout, page breaks without empty paragraphs). Limitations is an unheaded Discussion paragraph.
  - NLST501 preprocessing disclosed as reused from the authors' separate study under review (CARS-D-26-02136 in the cover letter); ethics wording: no additional review required under the data-use terms (no committee named).
  - Fig. 3 and Fig. S1 now include YOLO26n seed 0 (weights from analysis.json; Fig. S1 band shares checked against posthoc.json); Fig. 4a uses a true minus sign. Online Resource 1: file names removed, Table S3 footnote rewritten (working correlation per fit; NLST501 four-arm fit = independence; OR 0.629 vs 0.523 explained), subgroups with n < 15 shown as "n too small". Online Resource 2 page numbers regenerated from the new PDF.
