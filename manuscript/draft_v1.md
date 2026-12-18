# Draft v1: manuscript text (Markdown; not yet in the Springer template)

> **Journal rules:** follows `manuscript/COMPLIANCE_JJR.md` (Japanese Journal of Radiology author guide, received 19/12/2026), which replaces the earlier assumptions.
> - Original article: text ≤ 4,500 words excluding references; ≤ 8 figures; no stated reference limit (39 used).
> - Structured abstract ≤ 300 words (Purpose; Materials and methods; Results; Conclusion); 4–6 keywords; secondary abstract ≤ 50 words for Editorial Manager.
> - Vancouver references in square brackets; ≤ 6 authors, else first 6 + "et al".
> - Single-blind review: no anonymization.
> - Headings: Introduction, Materials and methods, Results, Discussion; the Conclusion is a subheading at the end of the Discussion (3 heading levels at most).
>
> **Open placeholders:** `[[YOLO26N: ...]]` (Results, Replications; and the rows of Tables 2–4; protocol secondary 5, still training), `[[TIMING]]` (inference time per scan, not yet measured), `[[WORDCOUNT]]`, `[[REPO URL]]`, `[[CRediT roles]]`. Do not submit while any placeholder remains.
>
> **Number source:** every result is copied from `results/analysis_summary.md` / `analysis.json` (primary analysis, generated 2026-12-18 15:47) and `results/amend2_summary.md` / `amend2.json` (Amendment 2, generated 2026-12-18 19:56). Numbers taken from other sources are listed under "Notes for the authors" at the end of this file.

---

## Title page

**Title:** Learning the CT intensity window did not improve subsolid lung nodule detection: a prespecified paired comparison on external screening CT

**Running title:** Learned intensity window for subsolid nodule detection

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

**Purpose:** Lung nodule detectors miss more ground-glass and part-solid (subsolid) nodules than solid nodules. Detectors usually see CT through one fixed lung window. We tested whether a learnable intensity transfer function raises subsolid sensitivity.

**Materials and methods:** The protocol was time-stamped before any training. A YOLO11n detector was trained on LIDC-IDRI (629 training scans) with three seeds per arm. The baseline arm (A0) used a fixed lung window, −1000 to 400 HU. Arm A1 learned a piecewise-linear transfer function from a bank of eight 175-HU windows (nine parameters). The external test set was LIDC-annot-NLST501 (492 series, 1,612 reference nodules; 456 subsolid by reader median). The primary endpoint was the A1 − A0 subsolid sensitivity difference at 1 false positive per scan, with a participant-level paired bootstrap 95% CI. H1 required a lower bound above 0 and solid non-inferiority (margin −3 percentage points [pp]).

**Results:** Subsolid sensitivity was 35.0% with A1 and 36.3% with A0, a difference of −1.3 pp (95% CI −3.5 to +0.9). Solid sensitivity was 52.5% versus 51.3% (+1.1 pp; 95% CI −0.2 to +2.4), which met non-inferiority. H1 was not supported. In a restricted analysis of nodules with high reader agreement on type, the subsolid difference was −2.4 pp (95% CI −4.7 to −0.1). A free 24-to-3 channel mixing arm (A2) and a 3D RetinaNet replication did not show a subsolid gain over A0.

**Conclusion:** A learnable intensity window did not improve subsolid nodule detection on external screening CT. The fixed lung window remains an adequate input for this detector.

**Keywords:** Lung neoplasms; Pulmonary nodule; Computed tomography; Deep learning; Computer-aided detection

**Secondary abstract (≤ 50 words, for Editorial Manager):** We tested whether a lung nodule detector that learns its own CT intensity window finds more ground-glass and part-solid nodules. On external screening CT, the learned window did not raise subsolid sensitivity (−1.3 percentage points; 95% CI −3.5 to +0.9). A fixed lung window remained adequate.

---

## Introduction

Low-dose CT screening reduces lung cancer mortality [1]. Screening programs and nodule guidelines treat subsolid nodules as a separate group [2–4]. These nodules include pure ground-glass (nonsolid) and part-solid nodules. Many of them belong to the adenocarcinoma spectrum, and part-solid nodules carry a substantial cancer risk [5, 6]. Missing them therefore matters, even when they grow slowly.

Artificial intelligence (AI) detectors now support CT reading in routine practice and screening [7, 8]. Studies from Japan report high nodule sensitivity for commercial deep-learning detectors [9, 10]. However, performance depends on slice thickness, dose and reconstruction [11, 12]. In a phantom study, no method detected 3-mm ground-glass nodules at any dose [12]. In routine clinical CT, commercial systems and radiologists showed different weakness profiles [13]. Computer-aided detection (CAD) of subsolid nodules has been weaker than that of solid nodules for more than a decade [14–17]. One commercial system detected about 70% of subsolid nodules at 1- to 3-mm slice thickness [16].

One plausible cause is the input encoding. Ground glass is a hazy increase in lung attenuation that does not hide the vessels [18]. Its CT numbers lie roughly between −800 and −300 Hounsfield units (HU). Most CT detectors receive one fixed lung window, for example −1000 to 400 HU, compressed to 256 gray levels. Ground glass then occupies a narrow band of these levels. The detector cannot recover contrast that the encoding has removed. Multi-window inputs and trainable window layers improved deep learning on brain and abdominal CT [19–21]. We found no study that let a lung nodule detector learn its own intensity window and tested the effect on subsolid nodules.

We therefore asked a narrow question. Does a learnable intensity transfer function raise subsolid sensitivity at a fixed false-positive rate, without lowering solid sensitivity? We fixed the hypotheses, arms, endpoints and margin in a time-stamped protocol before any model was trained. We tested the question on an external screening dataset with multi-reader nodule type ratings. We report the result in full, although it is negative.

## Materials and methods

### Ethics, study design and reporting

This retrospective study used only public, de-identified CT data from The Cancer Imaging Archive. Institutional review board approval and informed consent were therefore not required. The original data collections obtained ethics approval and participant consent under their own protocols.

This was a prespecified comparison of input encodings for one detector (Fig. 1). The protocol (version 1) and two amendments were committed to a version-controlled repository on 13 December 2026, before any model of this study was trained. Later notes recorded operational events only and changed no endpoint. The repository will be made public at submission. We followed the CLAIM 2024 checklist [22] and the relevant items of TRIPOD+AI [23]; the completed CLAIM checklist is given in Online Resource 2.

All models were trained on one GeForce RTX 3060 graphics processing unit (GPU) with 12 GB memory (NVIDIA, Santa Clara, CA, USA). The software was Python 3.12.3 with PyTorch 2.15.0 and ultralytics 8.4.231 for YOLO, and PyTorch 2.11.0 with MONAI 1.6.0 for RetinaNet. Frangi filtering used scikit-image 0.23.2.

### Use of a large language model

The large language model Claude Opus 5.5 (Anthropic, San Francisco, CA, USA) assisted with writing and checking the analysis code, running the prespecified analyses and drafting the manuscript text. It did not choose hypotheses, endpoints, margins or thresholds, which were fixed in the protocol. The authors reviewed all code, results and text and take full responsibility for them.

### Data

The development data were LIDC-IDRI [24–26]. We used every scan with slice thickness ≤ 2.5 mm. A reference nodule had marks from at least 3 of 4 readers and a mean diameter of at least 3 mm. Other findings were "irrelevant" and were neither hits nor false positives. Scans were split by participant (random seed 13) into 629 training, 89 validation and 179 test scans. The training, validation and test sets held 834, 121 and 237 reference nodules. On LIDC, nodule type came from the median reader texture score: 1–2 nonsolid, 3–4 part-solid and 5 solid. The LIDC test set held 36 subsolid nodules (22 nonsolid, 14 part-solid) and 201 solid nodules.

The external test set was LIDC-annot-NLST501 [27]. It provides LIDC-style multi-reader marks on CT scans of the National Lung Screening Trial [1]. Of its series, 492 were available. A reference nodule had marks from at least 2 readers and a diameter of at least 3 mm, giving 1,612 reference nodules. Each reader also rated texture on three levels: ground-glass/nonsolid (1), part-solid/mixed (2) and solid (3). Nodule type was the median of the linked reader ratings. A median of 2.5 counted as solid, a conservative choice fixed in the protocol. This gave 1,154 solid, 365 part-solid and 91 nonsolid nodules, and 2 of unknown type. The 456 subsolid nodules (nonsolid plus part-solid) formed the primary analysis set. The type file was written and committed before any training (see Deviations).

All CT volumes were linearly resampled along z to 1-mm slices and stored in HU. In-plane pixels kept their native spacing. Each detector input was built on the fly from these HU volumes.

### Input encoding and front-end arms

All arms shared the same input bank. For each axial slice, the range −1000 to 400 HU was split into K = 8 contiguous windows of 175 HU. Window k had lower edge $L_k = -1000 + 175(k-1)$ HU. Each window mapped HU linearly to 0–255 and clipped. The detector divides images by 255, so channel k of a slice is

$$c_k(h) = \min\!\left(1,\ \max\!\left(0,\ \frac{h - L_k}{175}\right)\right), \qquad k = 1,\dots,8, \tag{1}$$

where h is the CT number in HU, quantized to 256 levels before division. The input was 2.5D, with slices at z − 2, z and z + 2 mm. This gave 24 channels of 512 × 512 pixels.

A small front-end adapter mapped the 24 channels to 3 channels. Its output entered the unchanged first layer of the COCO-pretrained detector. For slice s and arm A0 or A1, the adapter output is

$$y_s(h) = \sum_{k=1}^{8} w_k\, c_k(h) + b. \tag{2}$$

- **A0, fixed lung window (baseline):** $w_k = 1/8$ and $b = 0$, not trainable. Equation (2) then equals $\min(1, \max(0, (h+1000)/1400))$, the usual lung window. A0 therefore reproduces a standard 3-channel 2.5D input.
- **A1, learnable transfer function (test arm):** the 8 weights and 1 bias of Eq. (2) were shared across the 3 slices. They started at the A0 values and were trained with the detector. Because each $c_k$ is a clipped ramp, $y_s(h)$ is a learnable piecewise-linear function of HU with breakpoints every 175 HU.
- **A2, learnable cross-slice mixing (secondary):** an unconstrained 1 × 1 convolution from 24 to 3 channels (72 weights and 3 biases), started at A0.
- **A3, three fixed windows (secondary, Amendment 1):** for each slice, three fixed windows of −850 to −350 HU, −1000 to 400 HU and −160 to 240 HU (9 channels). A learnable 1 × 1 convolution from 9 to 3 channels (27 weights and 3 biases) started at the lung-window channels.

### Detectors and training

The primary detector was YOLO11n [28] in the ultralytics library (version 8.4.231). It was chosen before this study as the best detector on validation in our earlier pipeline. Every arm used the same recipe: COCO-pretrained weights, 100 epochs at most, image size 512, batch 32, the default optimizer setting, and early stopping with patience 30 on validation fitness. Mosaic augmentation was switched off in the last 10 epochs. Hue, saturation and value augmentation was switched off for all arms, because it has no meaning on window-bank channels. Training images were all LIDC slices with a reference nodule box, plus an equal number of random nodule-free slices at least 4 mm from any nodule slice. A box on a 1-mm slice was the union of the reader contours within half a slice thickness. This gave 15,888 training and 2,078 validation images. Each arm of YOLO11n was trained with seeds 0, 1 and 2. The best-on-validation checkpoint was used. No test set was used for any choice.

Two replications were prespecified. YOLO26n was trained for A0 and A1 with seed 0 (protocol secondary 5). A 3D RetinaNet [29] from MONAI (version 1.6.0) tested a non-YOLO detector family (Amendment 1). It used a ResNet-50 backbone [30] with a feature pyramid network [31], three anchor shapes and an ATSS matcher. RetinaNet A0 received the lung window as 1 channel. RetinaNet A1 received the 8-window bank and a learnable 1 × 1 × 1 adapter from 8 to 1 channel, started at 1/8. Training settings were fixed in a dated note before training. Random patches of 128 × 128 × 64 voxels were drawn in batches of 4 for 40,000 iterations. About half of the patches were centered near a reference nodule. Patches were randomly flipped. We used SGD with a one-cycle learning rate (maximum 0.01), trained from scratch with seed 0, and kept the final weights.

### Inference, linking and scoring

YOLO inference ran on every 1-mm slice of the whole volume, with confidence ≥ 0.01 and non-maximum suppression at IoU 0.5. Boxes on consecutive slices were linked greedily into 3D candidates. A box joined a track when its center lay within the larger box half-width, or within 3 mm, of the track's last box. The candidate center was the confidence-weighted centroid, and its score was the maximum confidence. RetinaNet inference used a sliding window of 256 × 256 × 128 voxels with 25% overlap, a score threshold of 0.01 and at most 300 detections per scan.

A candidate hit a reference nodule when its center lay within the nodule radius (half the mean diameter), as in LUNA16 [32]. Candidates inside an irrelevant finding only were dropped. All other unmatched candidates were false positives. A nodule's score was the maximum score of its hits.

For each run r, the operating threshold $\tau_r$ gave 1 false positive per scan on the LIDC validation set. Let $f_{(1)} \ge f_{(2)} \ge \dots$ be the validation false-positive scores and $N_{\mathrm{val}} = 89$ the number of validation scans. Then

$$\tau_r = f_{(N_{\mathrm{val}}+1)}, \qquad \text{nodule } i \text{ detected by run } r \iff s_{i,r} > \tau_r. \tag{3}$$

The threshold was applied unchanged to both test sets.

### Endpoints

For arm A, nodule i received a detection fraction averaged over the three YOLO11n seeds:

$$d_i^{A} = \frac{1}{3}\sum_{r \in \{0,1,2\}} \mathbb{1}\!\left[s_{i,r}^{A} > \tau_r^{A}\right], \qquad \mathrm{Sens}_A(S) = \frac{1}{|S|}\sum_{i \in S} d_i^{A}. \tag{4}$$

The **primary endpoint** was the subsolid sensitivity difference on NLST501,

$$\Delta = \mathrm{Sens}_{A1}(S_{\mathrm{sub}}) - \mathrm{Sens}_{A0}(S_{\mathrm{sub}}). \tag{5}$$

The **key secondary endpoint (H2)** was the same difference for solid nodules. A1 was non-inferior if the lower bound of the 95% confidence interval (CI) exceeded −0.03 (−3 percentage points [pp]). **H1 was supported only if the lower bound of Δ was above 0 and H2 held.**

Secondary endpoints were reported with 95% CIs and were not used for claims:
- A2 versus A0 and A2 versus A1; A3 versus A0 and A3 versus A2;
- the same contrasts on the LIDC test set;
- nonsolid and part-solid subgroups, and size subgroups (3 to < 6, 6 to < 10, 10 to < 20 and ≥ 20 mm);
- the competition performance metric (CPM), the mean sensitivity at 1/8, 1/4, 1/2, 1, 2, 4 and 8 false positives per scan [32];
- the YOLO26n and RetinaNet replications of A1 versus A0;
- a size-adjusted logistic model;
- the learned A1 transfer functions, plotted per seed;
- a sensitivity analysis restricted to nodules on whose type (subsolid or solid) at least 75% of readers agreed.

Model size, computation (GFLOPs) and training time were descriptive. Inference time per scan was planned as one controlled run on the same GPU.

### Vessel and pleural context (Amendment 2, descriptive)

We asked whether any effect of A1 depended on the nodule surroundings. Multiscale Frangi vesselness [33] was computed with scikit-image [34] in a 48-mm cube around each NLST501 reference nodule and each false positive. Settings were fixed before any detector output existed: bright ridges, scales of 1.0, 1.5, 2.0 and 2.5 voxels, α = β = 0.5, and HU clipped to −1000 to 300. Vessel contact was the maximum vesselness in a shell from r to r + 3 mm, where r was half the mean diameter. Pleural contact meant a lung-mask boundary within r + 2 mm. The lung mask was HU < −400, the largest two connected components, with holes filled. A false positive was tubular when its center vesselness was at least the median vesselness at reference-nodule centers. Vesselness was never a model input.

### Statistics

CIs came from 10,000 participant-level paired bootstrap resamples (seed 15). Each resample drew participants with replacement and kept all their scans and nodules. The same resamples served every arm and contrast within a test set. With $m_p^{(b)}$ the number of times participant p appears in resample b, and p(i) the participant of nodule i,

$$\Delta^{(b)} = \frac{\sum_{i \in S_{\mathrm{sub}}} m_{p(i)}^{(b)} \left(d_i^{A1} - d_i^{A0}\right)}{\sum_{i \in S_{\mathrm{sub}}} m_{p(i)}^{(b)}}, \qquad \mathrm{CI}_{95\%} = \left[\, Q_{0.025}\!\left(\Delta^{(b)}\right),\ Q_{0.975}\!\left(\Delta^{(b)}\right) \right]. \tag{6}$$

For CPM, every free-response receiver operating characteristic (FROC) threshold was recomputed within each resample. The size-adjusted model was a logistic generalized estimating equation [35], fitted in statsmodels 0.15.0 [36]. It modeled detection on arm × subsolid plus log diameter, with participants as clusters and an exchangeable working correlation. There was one row per nodule, arm and seed. When the exchangeable fit did not converge to finite values, we refitted with an independence working correlation. One primary hypothesis was tested, so no multiplicity correction was applied.

### Deviations and operational notes

**Nodule-type rule.** The NLST501 type file was generated and committed on 13 December 2026, before training (commit 414d2f9). Its generating code was run inline at the time and was later recovered verbatim; the recovered script reproduces the locked file byte for byte. The code assigns a median of exactly 1.5 to part-solid, whereas the protocol text calls a median ≤ 1.5 nonsolid. This affected 58 reference nodules. It moves nodules only between nonsolid and part-solid. The subsolid set and the primary endpoint are therefore unchanged. The nonsolid and part-solid subgroups would differ under the written rule.

**Type linkage check.** For the high-agreement analysis, we rebuilt the per-reader ratings with a stricter linkage (finding identifier plus exact voxel volume). The rebuilt median matched the locked median for 1,424 of 1,612 reference nodules. For 82 nodules, the rebuilt median would move the nodule across the subsolid/solid boundary. We kept the locked type for every endpoint.

**Resumed runs.** A memory guard protected the shared workstation. It stopped YOLO11n A0 seed 0 at epoch 72, and the run continued from the epoch-71 checkpoint. Its best checkpoint (epoch 56) predates the stop, so the evaluated model was not affected. The guard also stopped YOLO11n A1 seed 0 at epoch 32. Training was then paused for scheduling, and the run continued from the epoch-31 checkpoint. All 501 model tensors were checked as restored, but the random-number state was not. The evaluated A1 seed-0 checkpoint (epoch 42) comes from the resumed part. No other run was resumed.

**Amendment 2 implementation choices.** The protocol did not specify some details, and we fixed them as follows. Frangi filtering ran on the stored grid (1 mm in z, native in-plane spacing). Shell and pleural distances were in millimeters. Cubes were truncated at the volume edge without padding. The lung mask was built on the whole volume. Air components touching the in-plane border were excluded before the two largest components were kept. Holes were filled slice by slice, because a 3D fill cannot close vessels that connect through the hilum. The tubular threshold used the median over all NLST501 reference nodules. Forty-three of the 456 subsolid nodule centers lay outside the lung mask and counted as pleural contact.

**Other analysis choices.** The protocol named no solid-tissue band for the transfer-function plot; we used −100 to 100 HU. The generalized estimating equation was fitted for A0 + A1 and for all four YOLO11n arms.

## Results

### Data and operating points

The NLST501 test set held 1,612 reference nodules from 492 series, and 457 participants had at least one reference nodule (Table 1). At the validation threshold, the realized false-positive rate on NLST501 averaged 0.86 per scan for A0 and 0.83 for A1 (Online Resource 1, Table S1). It was 1.00 for A2 and 0.96 for A3.

### Primary endpoint and H2

On NLST501, subsolid sensitivity was 35.0% (95% CI 30.7 to 39.4) with A1 and 36.3% (31.7 to 40.9) with A0 (Table 2). The A1 − A0 difference was −1.3 pp (95% CI −3.5 to +0.9; n = 456). The lower bound was not above 0, so the primary criterion was not met.

Solid sensitivity was 52.5% with A1 and 51.3% with A0. The difference was +1.1 pp (95% CI −0.2 to +2.4; n = 1,154). Its lower bound was above −3 pp, so A1 was non-inferior for solid nodules. Because the primary criterion failed, **H1 was not supported**.

### Secondary contrasts on NLST501

Table 3 lists all contrasts. A2 gave the highest subsolid sensitivity, 37.5%. The A2 − A0 subsolid difference was +1.2 pp (95% CI −0.6 to +2.9). The A2 − A1 difference was +2.5 pp (95% CI +0.7 to +4.2). This favored A2 over A1, but neither learnable arm improved on the fixed baseline. A3 did not differ from A0 (−0.3 pp; 95% CI −2.2 to +1.7) or from A2 (−1.5 pp; 95% CI −3.1 to +0.2).

By type, the A1 − A0 difference was −3.7 pp (95% CI −8.1 to +0.8; n = 91) for nonsolid nodules. It was −0.7 pp (95% CI −3.1 to +1.7; n = 365) for part-solid nodules. Across subsolid size bins, the intervals all included zero (Online Resource 1, Table S2). For subsolid nodules ≥ 20 mm, the estimate was +10.4 pp with a wide interval (95% CI −6.4 to +29.2; n = 16). Among solid nodules of 10 to < 20 mm, A1 was higher by 5.4 pp (95% CI +2.9 to +8.0; n = 141). This was one of many subgroup estimates and was not prespecified as a claim.

Over the whole FROC curve, CPM was 0.484 for A1 and 0.475 for A0 (Fig. 2). The difference was +0.010 (95% CI +0.000 to +0.019). CPM was lower for A2 than for A0 (−0.017; 95% CI −0.030 to −0.002) and than for A1 (−0.027; 95% CI −0.037 to −0.014).

### High reader agreement on type

The analysis kept 319 subsolid and 783 solid nodules with at least 75% reader agreement on type. The A1 − A0 subsolid difference was −2.4 pp (95% CI −4.7 to −0.1). The solid difference was +1.7 pp (95% CI +0.2 to +3.1). In this subset, A1 was slightly worse than A0 for subsolid nodules.

### Size-adjusted model

The generalized estimating equation for A0 and A1 on NLST501 used 9,660 rows from 457 participants. Subsolid type lowered the odds of detection (odds ratio [OR] 0.629; 95% CI 0.460 to 0.860). Log diameter raised them (OR 18.357; 95% CI 9.219 to 36.555). The A1 × subsolid interaction was 0.888 (95% CI 0.783 to 1.006; p = 0.0632). The main effect of A1 was 1.055 (95% CI 0.985 to 1.130). After size adjustment, therefore, there was no evidence that A1 helped subsolid nodules (Online Resource 1, Table S3).

### LIDC test set

On the LIDC test set, A0 detected 73.2% of subsolid and 85.9% of solid nodules (Online Resource 1, Table S4). The A1 − A0 differences were −4.6 pp for subsolid nodules (95% CI −11.5 to +1.2; n = 36) and −1.5 pp for solid nodules (95% CI −3.4 to +0.3). For all nodules, A1 was lower by 2.0 pp (95% CI −3.7 to −0.3). CPM was 0.789 for A1 and 0.793 for A0 (difference −0.005; 95% CI −0.027 to +0.017).

### Replications

With RetinaNet, the A1 − A0 subsolid difference on NLST501 was +0.4 pp (95% CI −2.5 to +3.4). The solid difference was +0.9 pp (95% CI −0.6 to +2.6). RetinaNet CPM was 0.481 for A1 and 0.492 for A0 (difference −0.011; 95% CI −0.022 to −0.002).

[[YOLO26N: A1 − A0 subsolid and solid sensitivity differences on NLST501 (seed 0) with 95% CIs and n; A0/A1 sensitivities; CPM per arm and difference; realized FP/scan on NLST501; one-sentence comparison with the YOLO11n primary result. Source: rerun src/analysis.py after A0_26n_s0 and A1_26n_s0 finish.]]

### Learned transfer functions

All three A1 seeds learned similar transfer functions (Fig. 3). Each function was much steeper than the lung window over the ground-glass range. All weights rose from their start of 1/8, except the weight of the 50 to 225 HU window. That weight became negative in every seed, which created a dip above soft-tissue attenuation. The RetinaNet A1 function was flatter and turned negative in the −125 to 50 HU window. Higher contrast in the ground-glass range, therefore, did not translate into higher subsolid sensitivity.

### Vessel and pleural context

A0 subsolid sensitivity rose with vessel contact: 19.7%, 34.0% and 55.3% across tertiles (Fig. 4a). It was 28.7% with pleural contact and 40.4% without. The A1 − A0 difference was close to zero in every stratum. It ranged from −1.9 pp (95% CI −4.4 to +0.7; no pleural contact) to −0.2 pp (95% CI −4.4 to +3.7; pleural contact). Fig. 5 shows subsolid nodules that both arms detected, that one arm detected and that both missed. The tubular share of false positives was similar across arms (Fig. 4b): 42.0% for A0 (95% CI 28.6 to 53.9) and 43.2% for A1 (95% CI 31.2 to 54.3).

### Model cost

A1 added 9 trainable parameters to the 2,604,883 of the A0 detector, and A2 added 75 (Table 4). Computation was 4.1051 GFLOPs per 512 × 512 slice stack for A0 and A1. YOLO11n runs stopped early after 58 to 86 epochs. Inference time per scan was [[TIMING]].

## Discussion

In this prespecified study, a learnable intensity window did not raise subsolid nodule sensitivity on external screening CT. The primary difference was −1.3 pp, with a 95% CI from −3.5 to +0.9 pp. The interval rules out a gain larger than 0.9 pp. Solid sensitivity was preserved, but the protocol required both conditions. The negative result held after size adjustment and in a second detector family. In nodules with high reader agreement on type, A1 was slightly worse than A0.

The learned functions show that the idea was implemented as intended. All three seeds stretched the ground-glass range, and they did so in a consistent way. The detector thus received more gray-level contrast where ground glass lies. Yet it did not find more subsolid nodules. A likely reason is that gray-level resolution was not the bottleneck. The fixed window already spreads the ground-glass band over a large share of its gray levels. A pretrained network can separate small intensity differences, provided the training data contain enough examples. LIDC holds few subsolid nodules: 140 of the 834 training nodules were subsolid. A better input encoding cannot replace missing training examples.

The vessel analysis supports this view. Subsolid sensitivity was lowest for nodules with little vessel contact and highest for those near vessels. Context and conspicuity, not window contrast, seem to drive these misses. Vessel-suppression software has been studied as an aid to readers for this reason [16, 37]. The share of tubular false positives was also similar across arms. A1 did not change which structures the detector confused with nodules.

The freer mixing arm (A2) had the highest subsolid sensitivity point estimate. Its gain over A1 was +2.5 pp, but its gain over A0 was +1.2 pp with an interval that included zero. A2 also had a lower CPM than A0 and A1, with more false positives at the operating point. We therefore read the A2 result as a secondary signal, not as evidence that cross-slice mixing helps. A future prespecified test would be needed. Hand-picked windows (A3) gave no benefit either. Together, the arms suggest that input encoding is a minor factor for this detector.

The results agree with clinical reports. Commercial detectors reach high overall sensitivity [9, 10], but performance depends on acquisition and nodule appearance [11–13]. Earlier CAD work found lower sensitivity for subsolid than for solid nodules [14–17]. Our data show the same gap: A0 detected 36.3% of subsolid and 51.3% of solid NLST501 nodules at 1 false positive per scan. The gap from development to external data was large for all arms. Subsolid sensitivity fell from 73.2% on the LIDC test set to 36.3% on NLST501 with A0. Such shifts are common when models meet new data [38, 39]. Absolute sensitivities on NLST501 should be read with the dataset's broader reference standard in mind: marks by 2 readers, including small nodules.

Negative results of this kind have practical value. Learnable window layers are simple to add, and they have helped on brain and abdominal CT [19–21]. Our data suggest that, for lung nodule detection with a fixed false-positive budget, this layer is unlikely to close the subsolid gap. Effort may be better spent on more subsolid training examples and on context-aware detection. Hybrid reading with radiologists also remains important [13].

### Limitations

This study has several limitations. The training set held few subsolid nodules, and the LIDC test set held only 36. A learnable window may behave differently with more subsolid training data. Nodule type on NLST501 rests on reader texture ratings with low agreement (Krippendorff's alpha 0.228, per the dataset documentation [27]). The prespecified high-agreement analysis addressed this and also showed no gain. The locked type file classified a median of exactly 1.5 as part-solid, against the written rule. This leaves the subsolid set and the primary endpoint unchanged, but it changes the nonsolid and part-solid subgroups. A stricter independent linkage would also move 82 nodules across the subsolid/solid boundary. One A1 run was resumed after a guard stop without its random-number state, and its evaluated checkpoint came from the resumed part. We tested one main detector with three seeds, plus two single-seed replications. Other architectures, full 3D inputs or larger models may respond differently. The adapter output was not bounded, so A1 could also change the input scale of the pretrained first layer. The study used retrospective public data only. It did not measure the effect on radiologists or on participant outcomes.

### Conclusion

In this prespecified study, a learnable intensity transfer function did not improve subsolid lung nodule sensitivity of a YOLO11n detector on external screening CT. The subsolid difference was −1.3 pp (95% CI −3.5 to +0.9), and H1 was not supported. Solid sensitivity was non-inferior. A fixed lung window remains an adequate input for this detector, and other strategies are needed to close the subsolid detection gap.

---

## Declarations

**Funding:** No funding was received for conducting this study.

**Competing interests:** The authors have no competing interests to declare that are relevant to the content of this article.

**Ethics approval:** This study used only public, de-identified datasets (LIDC-IDRI and LIDC-annot-NLST501 from The Cancer Imaging Archive). Institutional review board approval was therefore not required. The original data collections were approved by the review boards of the contributing institutions.

**Informed consent:** Informed consent was obtained by the original data collections. Consent to participate and consent to publish were not required for this secondary analysis of de-identified public data. No identifiable images are shown.

**Data availability:** LIDC-IDRI is available from The Cancer Imaging Archive (doi: 10.7937/K9/TCIA.2015.LO9QL9SX). LIDC-annot-NLST501 is available from The Cancer Imaging Archive under a CC BY 4.0 license (doi: 10.7937/Y2DX-E334). Per-nodule result files are included in the code repository.

**Code availability:** The protocol, amendments, code and result files will be made public in a GitHub repository at submission. [[REPO URL]]

**Authors' contributions:** [[CRediT roles to be confirmed by the authors, e.g. Quang-Tuyen Lai: conceptualization, methodology, software, formal analysis, writing – original draft; Thanh-Nghia Nguyen: supervision, writing – review and editing]]

**Use of AI tools:** During this work, the authors used Claude Opus 5.5 (Anthropic) to write and check analysis code, run the prespecified analyses and draft the manuscript text (see Materials and methods). The authors reviewed and edited all code, results and text, and take full responsibility for the content of this article.

---

## References

1. National Lung Screening Trial Research Team. Reduced lung-cancer mortality with low-dose computed tomographic screening. N Engl J Med. 2011;365:395–409. doi: 10.1056/NEJMoa1102873
2. Ashizawa K, Maruyama Y, Kobayashi T, Kondo T, Nakagawa T, Hatakeyama M, et al. Guidelines for the management of pulmonary nodules detected by low-dose CT lung cancer screening 6th edition: compiled by the Japanese Society of CT Screening. Jpn J Radiol. 2024. doi: 10.1007/s11604-024-01695-0
3. MacMahon H, Naidich DP, Goo JM, Lee KS, Leung ANC, Mayo JR, et al. Guidelines for management of incidental pulmonary nodules detected on CT images: from the Fleischner Society 2017. Radiology. 2017;284:228–43. doi: 10.1148/radiol.2017161659
4. Naidich DP, Bankier AA, MacMahon H, Schaefer-Prokop CM, Pistolesi M, Goo JM, et al. Recommendations for the management of subsolid pulmonary nodules detected at CT: a statement from the Fleischner Society. Radiology. 2013;266:304–17. doi: 10.1148/radiol.12120628
5. Travis WD, Brambilla E, Noguchi M, Nicholson AG, Geisinger KR, Yatabe Y, et al. International Association for the Study of Lung Cancer/American Thoracic Society/European Respiratory Society international multidisciplinary classification of lung adenocarcinoma. J Thorac Oncol. 2011;6:244–85. doi: 10.1097/JTO.0b013e318206a221
6. Hammer MM, Palazzo LL, Kong CY, Hunsaker AR. Cancer risk in subsolid nodules in the National Lung Screening Trial. Radiology. 2019;293:441–8. doi: 10.1148/radiol.2019190905
7. Chassagnon G, De Margerie-Mellon C, Vakalopoulou M, Marini R, Hoang-Thi TN, Revel MP, et al. Artificial intelligence in lung cancer: current applications and perspectives. Jpn J Radiol. 2023;41:235–44. doi: 10.1007/s11604-022-01359-x
8. Ardila D, Kiraly AP, Bharadwaj S, Choi B, Reicher JJ, Peng L, et al. End-to-end lung cancer screening with three-dimensional deep learning on low-dose chest computed tomography. Nat Med. 2019;25:954–61. doi: 10.1038/s41591-019-0447-x
9. Fukumoto W, Yamashita Y, Kawashita I, Higaki T, Sakahara A, Nakamura Y, et al. External validation of the performance of commercially available deep-learning-based lung nodule detection on low-dose CT images for lung cancer screening in Japan. Jpn J Radiol. 2024. doi: 10.1007/s11604-024-01704-2
10. Kozuka T, Matsukubo Y, Kadoba T, Oda T, Suzuki A, Hyodo T, et al. Efficiency of a computer-aided diagnosis (CAD) system with deep learning in detection of pulmonary nodules on 1-mm-thick images of computed tomography. Jpn J Radiol. 2020;38:1052–61. doi: 10.1007/s11604-020-01009-0
11. Higashibori H, Fukumoto W, Kusuda S, Yokomachi K, Mitani H, Nakamura Y, et al. Performance of a deep-learning-based lung nodule detection system using 0.25-mm thick ultra-high-resolution CT images. Jpn J Radiol. 2025;43:1842–8. doi: 10.1007/s11604-025-01828-z
12. Tsuchiya N, Kobayashi S, Nakachi R, Tomori Y, Yogi A, Iida G, et al. Application of a pulmonary nodule detection program using AI technology to ultra-low-dose CT: differences in detection ability among various image reconstruction methods. Jpn J Radiol. 2025;43:1303–12. doi: 10.1007/s11604-025-01781-x
13. Watanabe H, Morisaka H, Aoyagi K, Tozuka R, Wumu T, Ii T, et al. Diagnostic performance of commercial AI systems versus participating radiologists for pulmonary nodule detection in routine clinical practice. Jpn J Radiol. 2026;44:1779–90. doi: 10.1007/s11604-026-02029-y
14. Jacobs C, van Rikxoort EM, Twellmann T, Scholten ET, de Jong PA, Kuhnigk JM, et al. Automatic detection of subsolid pulmonary nodules in thoracic computed tomography images. Med Image Anal. 2014;18:374–84. doi: 10.1016/j.media.2013.12.001
15. Benzakoun J, Bommart S, Coste J, Chassagnon G, Lederlin M, Boussouar S, et al. Computer-aided diagnosis (CAD) of subsolid nodules: evaluation of a commercial CAD system. Eur J Radiol. 2016;85:1728–34. doi: 10.1016/j.ejrad.2016.07.011
16. Yoshida K, Takamatsu A, Toshima F, Kozaka K, Kitagawa T, Kobayashi T, et al. Computer-aided detection of subsolid nodules on chest computed tomography: assessment of visualization on vessel-suppressed images. J Comput Assist Tomogr. 2023;47:412–7. doi: 10.1097/RCT.0000000000001444
17. Silva M, Schaefer-Prokop CM, Jacobs C, Capretti G, Ciompi F, van Ginneken B, et al. Detection of subsolid nodules in lung cancer screening: complementary sensitivity of visual reading and computer-aided diagnosis. Invest Radiol. 2018;53:441–9. doi: 10.1097/RLI.0000000000000464
18. Hansell DM, Bankier AA, MacMahon H, McLoud TC, Müller NL, Remy J. Fleischner Society: glossary of terms for thoracic imaging. Radiology. 2008;246:697–722. doi: 10.1148/radiol.2462070712
19. Lee H, Yune S, Mansouri M, Kim M, Tajmir SH, Guerrier CE, et al. An explainable deep-learning algorithm for the detection of acute intracranial haemorrhage from small datasets. Nat Biomed Eng. 2019;3:173–82. doi: 10.1038/s41551-018-0324-9
20. Karki M, Cho J, Lee E, Hahm MH, Yoon SY, Kim M, et al. CT window trainable neural network for improving intracranial hemorrhage detection by combining multiple settings. Artif Intell Med. 2020;106:101850. doi: 10.1016/j.artmed.2020.101850
21. Zhang Y, Chen M, Zhang Z. Interpretable auto window setting for deep-learning-based CT analysis. Comput Biol Med. 2025;197:110994. doi: 10.1016/j.compbiomed.2025.110994
22. Tejani AS, Klontzas ME, Gatti AA, Mongan JT, Moy L, Park SH, et al. Checklist for Artificial Intelligence in Medical Imaging (CLAIM): 2024 update. Radiol Artif Intell. 2024;6:e240300. doi: 10.1148/ryai.240300
23. Collins GS, Moons KGM, Dhiman P, Riley RD, Beam AL, Van Calster B, et al. TRIPOD+AI statement: updated guidance for reporting clinical prediction models that use regression or machine learning methods. BMJ. 2024;385:e078378. doi: 10.1136/bmj-2023-078378
24. Armato SG 3rd, McLennan G, Bidaut L, McNitt-Gray MF, Meyer CR, Reeves AP, et al. The Lung Image Database Consortium (LIDC) and Image Database Resource Initiative (IDRI): a completed reference database of lung nodules on CT scans. Med Phys. 2011;38:915–31. doi: 10.1118/1.3528204
25. Armato SG 3rd, McLennan G, Bidaut L, McNitt-Gray MF, Meyer CR, Reeves AP, et al. Data from LIDC-IDRI [dataset]. The Cancer Imaging Archive. 2015. doi: 10.7937/K9/TCIA.2015.LO9QL9SX
26. Clark K, Vendt B, Smith K, Freymann J, Kirby J, Koppel P, et al. The Cancer Imaging Archive (TCIA): maintaining and operating a public information repository. J Digit Imaging. 2013;26:1045–57. doi: 10.1007/s10278-013-9622-7
27. Renoust B, Baudot P, Voyton CM, Chikbouni D, Foriel T, Haddou Y, et al. LIDC-IDRI-like multi-reader annotations of lung nodules on NLST CT scans (LIDC-annot-NLST501) [dataset]. The Cancer Imaging Archive. 2026. doi: 10.7937/Y2DX-E334
28. Redmon J, Divvala S, Girshick R, Farhadi A. You only look once: unified, real-time object detection. In: Proceedings of the IEEE Conference on Computer Vision and Pattern Recognition (CVPR); 2016. p. 779–88. doi: 10.1109/CVPR.2016.91
29. Lin TY, Goyal P, Girshick R, He K, Dollár P. Focal loss for dense object detection. IEEE Trans Pattern Anal Mach Intell. 2020;42:318–27. doi: 10.1109/TPAMI.2018.2858826
30. He K, Zhang X, Ren S, Sun J. Deep residual learning for image recognition. In: Proceedings of the IEEE Conference on Computer Vision and Pattern Recognition (CVPR); 2016. p. 770–8. doi: 10.1109/CVPR.2016.90
31. Lin TY, Dollár P, Girshick R, He K, Hariharan B, Belongie S. Feature pyramid networks for object detection. In: Proceedings of the IEEE Conference on Computer Vision and Pattern Recognition (CVPR); 2017. p. 936–44. doi: 10.1109/CVPR.2017.106
32. Setio AAA, Traverso A, de Bel T, Berens MSN, van den Bogaard C, Cerello P, et al. Validation, comparison, and combination of algorithms for automatic detection of pulmonary nodules in computed tomography images: the LUNA16 challenge. Med Image Anal. 2017;42:1–13. doi: 10.1016/j.media.2017.06.015
33. Frangi AF, Niessen WJ, Vincken KL, Viergever MA. Multiscale vessel enhancement filtering. In: Wells WM, Colchester A, Delp S, editors. Medical Image Computing and Computer-Assisted Intervention – MICCAI'98. Lecture Notes in Computer Science, vol 1496. Berlin: Springer; 1998. p. 130–7. doi: 10.1007/BFb0056195
34. van der Walt S, Schönberger JL, Nunez-Iglesias J, Boulogne F, Warner JD, Yager N, et al. scikit-image: image processing in Python. PeerJ. 2014;2:e453. doi: 10.7717/peerj.453
35. Liang KY, Zeger SL. Longitudinal data analysis using generalized linear models. Biometrika. 1986;73:13–22. doi: 10.1093/biomet/73.1.13
36. Seabold S, Perktold J. Statsmodels: econometric and statistical modeling with Python. In: Proceedings of the 9th Python in Science Conference (SciPy 2010); 2010. p. 92–6. doi: 10.25080/Majora-92bf1922-011
37. Takaishi T, Ozawa Y, Bando Y, Yamamoto A, Okochi S, Suzuki H, et al. Incorporation of a computer-aided vessel-suppression system to detect lung nodules in CT images: effect on sensitivity and reading time in routine clinical settings. Jpn J Radiol. 2021;39:159–64. doi: 10.1007/s11604-020-01043-y
38. Zech JR, Badgeley MA, Liu M, Costa AB, Titano JJ, Oermann EK. Variable generalization performance of a deep learning model to detect pneumonia in chest radiographs: a cross-sectional study. PLoS Med. 2018;15:e1002683. doi: 10.1371/journal.pmed.1002683
39. Varoquaux G, Cheplygina V. Machine learning for medical imaging: methodological failures and recommendations for the future. NPJ Digit Med. 2022;5:48. doi: 10.1038/s41746-022-00592-y

---

## Proposed figures (with file mapping; captions follow JJR: bold "Fig. n", no full stop at the end; final files Fig1.eps/.tif etc.)

- **Fig. 1. Study workflow.** File: `manuscript/figs/Figure_1.pdf` / `.png` (drawn by `src/fig_workflow.py`; exists). Caption: **Fig. 1** Study workflow. (a) Three 1-mm CT slices (z − 2, z, z + 2 mm) in Hounsfield units (HU); inset, a ground-glass nodule. (b) Each slice is split into eight contiguous 175-HU windows; the mean of the eight channels equals the usual lung window. (c) Four front-end arms map the bank to the detector input: A0, fixed lung window (baseline); A1, learnable piecewise-linear transfer function (8 weights + 1 bias); A2, free 24-to-3 mixing; A3, three fixed windows with learnable 9-to-3 mixing. (d) The detector is unchanged (YOLO11n, three seeds; replications with YOLO26n and a 3D RetinaNet for A0 and A1). (e) Whole-scan detection; the threshold for 1 false positive per scan is set on LIDC validation and frozen for the test sets. (f) The primary endpoint is the paired A1 − A0 subsolid sensitivity difference on NLST501, with solid non-inferiority as a safety condition; the confidence intervals come from 10,000 participant-level bootstrap resamples Note: CT thumbnails are from LIDC-IDRI development slices; the panel-f example crops were checked on 18/12 and all come from the LIDC training split (LIDC-IDRI-0016, -0187, -0636).
- **Fig. 2. FROC curves.** File: `results/figures/froc_per_arm.pdf` / `.png`. Caption: **Fig. 2** Free-response receiver operating characteristic curves for all reference nodules on (a) NLST501 and (b) the LIDC-IDRI test set. YOLO11n curves average three seeds; RetinaNet 3D curves are seed 0. The dash-dot vertical line marks 1 false positive per scan. CPM, competition performance metric (mean sensitivity at 1/8 to 8 false positives per scan) (After YOLO26n finishes, the figure gains two curves when `src/analysis.py` is rerun.)
- **Fig. 3. Learned transfer functions.** File: `results/figures/a1_transfer_functions.pdf` / `.png`. Caption: **Fig. 3** Learned A1 intensity transfer functions (adapter output versus CT number) for the three YOLO11n seeds and the RetinaNet 3D seed 0. The black line is the fixed lung window (A0), which is also the A1 starting point. Shaded bands: ground glass, −800 to −300 HU; solid soft tissue, −100 to 100 HU
- **Fig. 4. Vessel and pleural context (Amendment 2).** File: `results/figures/amend2.pdf` / `.png`. Caption: **Fig. 4** (a) A1 − A0 subsolid sensitivity difference on NLST501 (YOLO11n, seeds averaged) overall, by tertile of vessel contact (maximum Frangi vesselness in a shell from r to r + 3 mm) and by pleural contact; bars are participant-level bootstrap 95% CIs. (b) Share of false positives at 1 false positive per scan whose center is tubular (vesselness at least the median at reference-nodule centers), per arm; numbers above bars give tubular/all false positives
- **Fig. 5. Example detections.** File: `results/figures/Fig5_examples.pdf` / `.png` (drawn by `src/fig_examples.py` from the saved candidate files; no new inference). Caption: **Fig. 5** Example detections of subsolid reference nodules on NLST501 with YOLO11n seed 0, at the threshold set for 1 false positive per scan on LIDC validation. Each panel is an axial 60-mm crop through the nodule center in the lung window (−1000 to 400 HU). (a, b) Detected by A0 and A1; (c, d) missed by both arms; (e) detected by A0 only; (f) detected by A1 only. Dashed circle, reference nodule; square, A0 candidate above the threshold; diamond, A1 candidate above the threshold; scale bar, 10 mm. Cases were chosen by a fixed rule: in each detection pattern, the nodule whose diameter was closest to the median subsolid diameter, one nodule per participant. Images from LIDC-annot-NLST501 [27], The Cancer Imaging Archive, CC BY 4.0
- **Optional Fig. 6. Forest plot of all NLST501 contrasts. TO MAKE.** From `analysis.json` (`contrasts.nlst501`, `high_agreement`).

## Proposed tables

- **Table 1. Data characteristics.** LIDC-IDRI training/validation/test scans (629/89/179) and reference nodules (834/121/237) with type counts; NLST501 series (492), participants with ≥ 1 reference nodule (457), reference nodules (1,612) by type (solid 1,154; part-solid 365; nonsolid 91; unknown 2) and by size bin. *Source: `analysis.json` → `data`; LIDC training counts from `~/paper13/data/meta` (not in the results files; see report). Size-bin counts per type: from `subgroups` n values.*
- **Table 2. Sensitivity at the operating point on NLST501, by arm and nodule type, with 95% CIs.** *Source: analysis_summary.md, "Sensitivity at the operating point, nlst501". Add YOLO26n rows: `[[YOLO26N: rows]]`.*
- **Table 3. Paired contrasts on NLST501 (subsolid, solid, all), including the primary endpoint and H2 in bold, the high-agreement analysis and CPM differences.** *Source: analysis_summary.md "Contrasts, nlst501", "CPM, nlst501", "High reader agreement". Add `[[YOLO26N: A1−A0 row]]`.*
- **Table 4. Model size, computation and training time.** Parameters, adapter parameters, GFLOPs, epochs or iterations, median seconds per epoch (or per 1,000 iterations), resumed (yes/no), inference time `[[TIMING]]`. *Source: analysis_summary.md "Descriptive"; YOLO26n rows `[[YOLO26N: descriptive]]`.*
- **Online Resource 1, Table S1.** Operating thresholds and realized false positives per scan per run.
- **Online Resource 1, Table S2.** Subgroup differences (type and size) on NLST501 and LIDC test.
- **Online Resource 1, Table S3.** Generalized estimating equation estimates (both test sets, A0–A1 and all four arms).
- **Online Resource 1, Table S4.** LIDC test set sensitivities, contrasts and CPM.
- **Online Resource 1, Table S5.** Amendment 2 strata and tubular false-positive shares (from amend2_summary.md).
- **Online Resource 1, Table S6.** Learned A1 weights and biases per seed (from `analysis.json` → `transfer_functions_A1`).

## Notes for the authors (not part of the manuscript)

- **Numbers not in the results files** (checked against their source, but please confirm):
  - 834 / 121 / 237 LIDC reference nodules per split, 140 subsolid training nodules (65 nonsolid + 75 part-solid), and 15,888 / 2,078 training / validation images: counted from `~/paper13/data/meta/nodules.csv` and `~/paper13/data/yolo/images/` (121 and 237 also appear in `analysis.json`).
  - 58 reference nodules with a median of exactly 1.5: counted from `results/nlst501_reader_type.csv`.
  - Best checkpoint of YOLO11n A1 seed 0 = epoch 42 (after the resume at epoch 31): from `runs/A1_11n_s0/results.csv`, with the ultralytics fitness 0.1 × mAP50 + 0.9 × mAP50-95. The same rule gives epoch 56 for A0 seed 0, which matches the protocol note.
  - Software versions (Python 3.12.3, PyTorch 2.15.0 / 2.11.0, scikit-image 0.23.2): read from the two virtual environments.
- **Linking rule:** the protocol calls the 3D linking "gap-tolerant". The reused code (`~/paper13/src/detect.py`, `link`) joins boxes only on consecutive 1-mm slices. The Methods describe the code as run. Please decide whether the protocol wording needs a note.
- **Overlap policy:** the data preparation, split, linking and scoring are reused from the unpublished YOLO-versions study (bài 13). JJR asks to disclose related submissions. Mention it in the cover letter, and keep the reused Methods text transparent.
- **Figures (done 18/12):** Figs 1-5 redrawn at 174 mm with Arial-compatible Liberation Sans 8-10 pt, panel letters a, b, ..., no in-figure titles; files out/Fig1-5 (.tif RGB 600 dpi, vector .pdf; .eps for Figs 2-5). Fig. 5 (example detections) added.
- **Online Resource 2:** the completed CLAIM 2024 checklist is still TO MAKE.

