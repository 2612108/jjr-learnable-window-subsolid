"""Bài 15 Electronic Supplementary Material for the Japanese Journal of Radiology.
  ESM_1.docx: Online Resource 1 = supplementary methods text (moved from the main text), Tables S1-S7, Fig. S1.
  ESM_2.docx: Online Resource 2 = CLAIM 2024 checklist with section and page references to out/Manuscript_JJR.pdf.
Numbers come only from results/analysis.json, amend2.json, posthoc.json and posthoc_cpm_subsolid.json. Header on every file: title, journal,
authors, affiliation and e-mail of the corresponding author (JJR / Springer Supplementary Information rules).
CLAIM 2024 items: the 44 item topics were checked on 19/12/2026 against the published article (Tejani et al, Radiol Artif Intell 2024;6:e240300,
PMC11304031); the wording below is abbreviated, not verbatim.
usage: ~/paper_fm/venv/bin/python manuscript/build_esm.py   (after build_docx.py and the PDF render of the manuscript)"""
import os, re, json
from docx import Document
from docx.shared import Pt, Cm
from docx.enum.section import WD_ORIENT
from docx.enum.text import WD_ALIGN_PARAGRAPH
import build_docx as B

H = B.H; P = B.P; OUT = B.OUT; MD = B.MD
RES = B.RES; A2 = json.load(open(f"{P}/results/amend2.json")); PH = json.load(open(f"{P}/results/posthoc.json"))
PC = json.load(open(f"{P}/results/posthoc_cpm_subsolid.json"))
TITLE = B.TITLE; JOURNAL = "Japanese Journal of Radiology"
AUTH = "Quang-Tuyen Lai, Thanh-Nghia Nguyen"
AFF = "Faculty of Electrical and Electronics Engineering, HCMC University of Technology and Engineering, 1 Vo Van Ngan Street, Ho Chi Minh City 700000, Vietnam"
CORR = "Thanh-Nghia Nguyen, nghiant@hcmute.edu.vn"
DETN = {"11n": "YOLO11n", "retina": "3D RetinaNet", "26n": "YOLO26n"}
ARMN = {"A0": "A0", "A1": "A1", "A2": "A2", "A3": "A3"}
SETN = {"nlst501": "NLST501", "lidc_test": "LIDC-IDRI test"}


def doc(landscape=False):
    d = Document(); B.base(d); s = d.sections[0]
    if landscape: s.orientation = WD_ORIENT.LANDSCAPE; s.page_width, s.page_height = s.page_height, s.page_width
    st = d.styles["Normal"]; st.paragraph_format.line_spacing = 1.15
    s.footer.is_linked_to_previous = False
    return d


def header(d, which, desc):
    B.para(d, f"**{which}**", size=12, after=4)
    B.para(d, desc, after=6)
    B.para(d, f"**Article title:** {TITLE}", after=2)
    B.para(d, f"**Journal:** {JOURNAL}", after=2)
    B.para(d, f"**Authors:** {AUTH}", after=2)
    B.para(d, f"**Affiliation of the corresponding author:** {AFF}", after=2)
    B.para(d, f"**Corresponding author:** {CORR}", after=10)


def tbl(d, cap, rows, widths, notes, textw=B.TEXTW, left=False):
    old = B.TEXTW; B.TEXTW = textw
    B.para(d, cap, keep=True, spacing=1.0, after=4); B.table(d, rows, widths, notes); B.para(d, "", after=6)
    trs = d.tables[-1].rows  # layout: a short table stays on one page with its note; a long one never leaves its note alone on the next page
    for row in (trs if len(trs) <= 32 else trs[-3:]):
        for c in row.cells:
            for q in c.paragraphs: q.paragraph_format.keep_with_next = True
    if left:
        for row in d.tables[-1].rows:
            for c in row.cells:
                for q in c.paragraphs: q.alignment = WD_ALIGN_PARAGRAPH.LEFT
    B.TEXTW = old


def pv(p): return "< 0.001" if p < 0.001 else f"{p:.3f}"
def pp(c): return B.pp(c) if c and c.get("est") is not None else "n/a"
def pct(c): return B.pct(c) if c else "n/a"
def lab(k):  # "A1-A0_11n" -> "YOLO11n A1 − A0"
    c, det = k.rsplit("_", 1); return f"{DETN[det]} {c.replace('-', ' − ')}"
def armlab(k): a, det = k.split("_"); return f"{DETN[det]} {a}"


def esm1():
    d = doc(); header(d, "Online Resource 1",
                      "Supplementary methods, Tables S1–S7 and Fig. S1. Post hoc analyses (Table S7, Fig. S1) were not specified in the protocol and are labeled post hoc.")
    # ---------------- supplementary methods (moved from the main text)
    B.heading(d, "Supplementary methods", 1)
    blk = re.search(r"^## Proposed tables\n(.*?)(?=^## )", MD, re.S | re.M).group(1)
    for key, head in (("Online Resource 1, text (methods moved", "Implementation details"), ("Online Resource 1, text (Amendment 2", "Amendment 2 implementation choices")):
        line = next(l for l in blk.split("\n") if l.startswith(f"- **{key}"))
        txt = line.split(".** ", 1)[1].strip()
        B.heading(d, head, 2)
        for sent_block in re.split(r"(?<=\.) (?=(?:3D RetinaNet:|RetinaNet inference:|Frangi settings|Lung mask:|Other analysis choices:|False positives clustered))", txt):
            B.para(d, sent_block, after=4)
    # ---------------- Table S1 operating points
    OP = RES["operating_points"]
    rows = [["Run", "Threshold", "FP/scan, LIDC-IDRI validation", "FP/scan, LIDC-IDRI test", "FP/scan, NLST501"]]
    for r, v in OP.items():
        a, det, s = r.split("_")
        rows.append([f"{DETN[det]} {a} seed {s[1:]}", f"{v['threshold']:.4f}", f"{v['fp_per_scan_lidc_val']:.2f}", f"{v['fp_per_scan_lidc_test']:.2f}", f"{v['fp_per_scan_nlst501']:.2f}"])
    tbl(d, "**Table S1** Operating thresholds (1 false positive per scan on LIDC-IDRI validation) and realized false positives per scan, per run",
        rows, [4, 2, 3, 3, 3], ["The threshold of each run was set on LIDC-IDRI validation and applied unchanged to both test sets. FP, false positive"])
    # ---------------- Table S2 subgroups
    for s in ("nlst501", "lidc_test"):
        SG = RES["subgroups"][s]; rows = [["Contrast", "Subgroup", "n", "Difference, pp (95% CI)"]]
        for k, gs in SG.items():
            for g, c in gs.items():
                gl = g.replace("subsolid|", "Subsolid, ").replace("solid|", "Solid, ").replace("nonsolid", "Nonsolid").replace("partsolid", "Part-solid")
                gl = gl.replace("3-<6", "3 to < 6 mm").replace("6-<10", "6 to < 10 mm").replace("10-<20", "10 to < 20 mm").replace(">=20", "≥ 20 mm")
                rows.append([lab(k), gl, n_(c["n"]), pp(c) if c["n"] >= 15 else "n too small"])  # no CI for n < 15
        tbl(d, f"**Table S2{'a' if s == 'nlst501' else 'b'}** Subgroup differences in sensitivity at the operating point, {SETN[s]} (protocol secondary 3)", rows, [4, 4, 1.5, 5],
            ["YOLO11n values average the per-nodule detection over seeds 0–2; 3D RetinaNet and YOLO26n are seed 0. 95% CIs from 10,000 participant-level "
             "paired bootstrap resamples; in small subgroups, resamples without a nodule of the subgroup were dropped. "
             "Subgroups with fewer than 15 nodules are marked \"n too small\" and no estimate is given. Signs of values that round to zero show the direction of the "
             "unrounded value. CI, confidence interval; pp, percentage points"])
    # ---------------- Table S3 GEE
    G = RES["gee"]; rows = [["Test set and arms", "Term", "OR (95% CI)", "p"]]
    tn = {"Intercept": "Intercept", "subsolid": "Subsolid (vs solid)", "logd": "log diameter (per log mm)"}
    for s in ("nlst501", "lidc_test"):
        for ar, v in G[s].items():
            first = True
            for t, c in v["terms"].items():
                tl = tn.get(t, t); m = re.match(r"C\(arm, Treatment\('A0'\)\)\[T\.(A\d)\](:subsolid)?", t)
                if m: tl = f"Arm {m.group(1)} (vs A0)" + (" × subsolid" if m.group(2) else "")
                head = f"{SETN[s]}, {ar.replace('_', ' + ')} ({n_(v['n_rows'])} rows, {v['n_clusters']} participants, {v['working_correlation']} working correlation)" if first else ""
                rows.append([head, tl, f"{c['OR']:.3f} ({c['OR_ci'][0]:.3f}–{c['OR_ci'][1]:.3f})", pv(c['p'])]); first = False
    tbl(d, "**Table S3** Size-adjusted logistic generalized estimating equation of detection (protocol secondary 6)", rows, [5.5, 4.5, 3.5, 1.5],
        ["Model: logit P(detected) ~ arm (reference A0) × subsolid + log diameter, logistic generalized estimating equation (statsmodels "
         f"{G['statsmodels']}). One row per nodule, arm and seed (binary detection at the operating point); participants are clusters. Working correlation "
         "(shown per fit): exchangeable; independence when the exchangeable fit did not converge to finite values, which was the case only for the NLST501 "
         "four-arm fit. The NLST501 subsolid OR differs between the two fits ("
         f"{G['nlst501']['A0_A1']['terms']['subsolid']['OR']:.3f} versus {G['nlst501']['A0_A1_A2_A3']['terms']['subsolid']['OR']:.3f}) because the fits "
         "differ in the arms included (A0 + A1 versus all four arms) and in the working correlation (exchangeable versus independence), which weights "
         "participants differently; the log-diameter OR changed as well. CI, confidence interval; OR, odds ratio"])
    # ---------------- Table S4 LIDC test
    S = RES["sensitivity_at_op"]["lidc_test"]; C = RES["contrasts"]["lidc_test"]; CP = RES["cpm"]["lidc_test"]
    n0 = S["A0_11n"]
    rows = [["Arm or contrast", f"Subsolid (n = {n0['subsolid']['n']})", f"Solid (n = {n0['solid']['n']})", f"All (n = {n0['all']['n']})", "CPM (95% CI)"]]
    for k, v in S.items():
        cp = CP["per_arm"].get(k); rows.append([armlab(k), pct(v["subsolid"]), pct(v["solid"]), pct(v["all"]), f"{cp['cpm']:.3f} ({cp['cpm_ci'][0]:.3f}–{cp['cpm_ci'][1]:.3f})" if cp else "n/a"])
    for k, v in C.items():
        cd = CP["arm_differences"].get(k); rows.append([lab(k), pp(v["subsolid"]), pp(v["solid"]), pp(v["all"]), B.cpmd(cd) if cd else "n/a"])
    tbl(d, "**Table S4** LIDC-IDRI test set: sensitivity at the operating point, paired differences and CPM", rows, [3.6, 2.9, 2.9, 2.9, 4.2],
        ["Sensitivity, % (95% CI); differences, percentage points (95% CI); CPM on the 0–1 scale. YOLO11n values average seeds 0–2; 3D RetinaNet and YOLO26n are seed 0. "
         "CI, confidence interval; CPM, competition performance metric (mean sensitivity at 1/8 to 8 false positives per scan)"])
    # ---------------- Table S5 raw A1 weights
    TF = RES["transfer_functions_A1"]; edges = [(-1000 + 175 * i, -1000 + 175 * (i + 1)) for i in range(8)]
    rows = [["Run"] + [f"w{i + 1} ({lo} to {hi} HU)".replace("-", "−") for i, (lo, hi) in enumerate(edges)] + ["b"]]
    def f4(x): return f"{x:.4f}".replace("-", "−")
    for r, v in TF.items():
        a, det, s = r.split("_"); rows.append([f"{DETN[det]} seed {s[1:]}"] + [f4(w) for w in v["w"]] + [f4(v["b"])])
    rows.append(["A0 (start of A1)"] + [f4(0.125)] * 8 + [f4(0.0)])
    tbl(d, "**Table S5** Learned A1 weights w1–w8 and bias b of Eq. (2), per run", rows, [2.6] + [1.3] * 9,
        ["YOLO values are the exponential-moving-average weights of the evaluated best checkpoint; 3D RetinaNet values are the final weights. The adapter "
         "had no separate optimizer setting: its 9 parameters were updated with the detector (plain SGD part of MuSGD, momentum 0.9, initial learning rate 0.01, "
         "weight decay 0.0005) under the detector's warm-up and learning-rate schedule. Window *k* spans the HU range in its column heading. HU, Hounsfield units; "
         "MuSGD, the optimizer chosen by the ultralytics \"auto\" setting; SGD, stochastic gradient descent"])
    # ---------------- Table S6 Amendment 2
    rows = [["Stratum (NLST501 subsolid nodules)", "n", "A0 sensitivity", "A1 sensitivity", "A1 − A0, pp (95% CI)"]]
    for k, v in A2["strata"].items():
        kl = k[0].upper() + k[1:]
        m = re.match(r"Vessel contact T(\d) \((.*?)[\])]$", kl)
        if m: kl = f"Vessel contact, tertile {m.group(1)} (" + {"1": m.group(2).replace("<= ", "≤ "), "2": "> " + m.group(2).replace("-", " to "), "3": m.group(2)}[m.group(1)] + ")"
        kl = kl.replace("Pleural contact yes", "Pleural contact, yes").replace("Pleural contact no", "Pleural contact, no")
        rows.append([kl, n_(v["n"]), f"{100 * v['sens_A0']:.1f}%", f"{100 * v['sens_A1']:.1f}%", pp(v["diff"]) if "diff" in v else pp(v)])
    tbl(d, "**Table S6a** Amendment 2: A1 − A0 subsolid sensitivity by vessel and pleural contact (YOLO11n, seeds averaged)", rows, [5.5, 1.2, 2.2, 2.2, 4],
        ["Vessel contact: maximum Frangi vesselness in a shell from *R* to *R* + 3 mm, where *R* is the nodule radius; tertile cut-points on the 456 NLST501 subsolid nodules. Pleural contact: "
         "lung-mask boundary within *R* + 2 mm. CI, confidence interval; pp, percentage points"])
    rows = [["Arm", "Runs", "False positives (pooled)", "Mean FP/scan per run", "Tubular", "Tubular share, % (95% CI)"]]
    for k, v in A2["tubular_fp"].items():
        rows.append([armlab(k), str(len(v["runs"])), n_(v["n_fp"]), f"{v['fp_per_scan']:.2f}", n_(v["n_tubular"]), f"{100 * v['share']:.1f} ({100 * v['ci'][0]:.1f}–{100 * v['ci'][1]:.1f})"])
    tbl(d, "**Table S6b** Amendment 2: share of tubular false positives at the operating point on NLST501", rows, [3.5, 1.2, 2.6, 2.6, 1.8, 3.6],
        [f"Tubular: vesselness at the candidate center at least the median at NLST501 reference-nodule centers ({A2['median_vesselness_ref_centres']['value']:.4f}). CI, confidence interval; FP, false positive"])
    # ---------------- Table S7 post hoc
    MF = PH["matched_fp"]; rows = [["POST HOC analysis", "Contrast", "Subsolid, pp (95% CI)", "Solid, pp (95% CI)"]]
    for f in ("1.0", "0.5"):
        first = True
        for k, v in MF[f"at_{f}_fp_per_scan"]["contrasts"].items():
            rows.append([f"Matched {f} FP/scan on NLST501 (threshold tuned on the test set)" if first else "", lab(k), pp(v["subsolid"]), pp(v["solid"])]); first = False
    first = True
    for sd, v in PH["per_seed"]["per_seed"].items():
        rows.append(["Per seed, protocol operating point" if first else "", f"YOLO11n A1 − A0, seed {sd[-1]}", pp(v["primary_subsolid"]), pp(v["H2_solid"])]); first = False
    bs = PH["per_seed"]["between_seed_sd"]
    rows.append(["", "Between-seed SD of the difference", f"{100 * bs['primary_subsolid']:.2f} pp", f"{100 * bs['H2_solid']:.2f} pp"])
    tbl(d, "**Table S7a** POST HOC: matched false-positive rates and per-seed differences on NLST501", rows, [4.5, 4, 3.5, 3.5],
        ["Not prespecified; descriptive only; does not change the protocol decision on H1. Matched thresholds were tuned on NLST501 itself and kept fixed "
         "inside the bootstrap. CI, confidence interval; FP, false positive; pp, percentage points; SD, standard deviation"])
    AT = PH["alt_type_labels"]; rows = [["POST HOC type labels", "Contrast", "Group", "n", "Difference, pp (95% CI)"]]
    a = AT["a_protocol_rule"]
    for key, cl, lb in (("A1_A0_11n", "YOLO11n A1 − A0", "Written protocol rule (median 1.5 = nonsolid)"), ("A1_A0_11n_locked", "YOLO11n A1 − A0", "Locked labels (as in the main analysis)"),
                        ("A1_A0_retina", "3D RetinaNet A1 − A0", "Written protocol rule (median 1.5 = nonsolid)"), ("A1_A0_retina_locked", "3D RetinaNet A1 − A0", "Locked labels (as in the main analysis)")):
        for g, c in a[key].items(): rows.append([lb, cl, g.replace("nonsolid", "Nonsolid").replace("partsolid", "Part-solid"), n_(c["n"]), pp(c)])
    b = AT["b_rebuilt_reader_medians"]
    for g, gl in (("primary_subsolid", "Subsolid"), ("H2_solid", "Solid")):
        rows.append(["Rebuilt reader medians (stricter linkage)", "YOLO11n A1 − A0", gl, n_(b[g]["n"]), pp(b[g])])
    tbl(d, "**Table S7b** POST HOC: alternative nodule-type labels on NLST501", rows, [5, 3.5, 2.2, 1.2, 3.8],
        ["Locked type labels were kept for every prespecified endpoint (see Deviations and operational notes in the main text). CI, confidence interval; pp, percentage points"])
    V = PH["vessel_contact_size_adjusted"]; rows = [["POST HOC vessel model", "Term", "OR (95% CI)", "p"]]
    tn = {"Intercept": "Intercept", "vc": "Vessel contact (per SD)", "logd": "log diameter", "partsolid": "Part-solid (vs nonsolid)"}
    for arm, fits in V["fits"].items():
        if arm.startswith("joint"): continue
        for kind in ("unadjusted", "adjusted"):
            fit = fits[kind]; first = True
            for t, c in fit["terms"].items():
                if t == "Intercept": continue
                rows.append([f"{armlab(arm)}, {kind} ({fit['n_rows']} nodules, {fit['n_clusters']} participants)" if first else "", tn.get(t, t),
                             f"{c['OR']:.3f} ({c['OR_ci'][0]:.3f}–{c['OR_ci'][1]:.3f})", pv(c['p'])]); first = False
    tbl(d, "**Table S7c** POST HOC: vessel contact (per SD) and detection of NLST501 subsolid nodules, logistic generalized estimating equation without and with adjustment for log diameter and type", rows, [4.5, 5, 3.5, 1.5],
        ["Outcome per nodule: detection fraction over seeds 0–2 (YOLO11n) or binary detection (3D RetinaNet, seed 0) at the protocol operating point; "
         "exchangeable working correlation within participant; robust standard errors. Vessel contact: maximum Frangi vesselness in the *R* to *R* + 3 mm shell (*R*, nodule radius). "
         f"Spearman correlation of vessel contact with diameter: {V['spearman_vessel_vs_diameter']['rho']:.2f}. CI, confidence interval; OR, odds ratio; SD, standard deviation"])
    rows = [["POST HOC subsolid-only FROC", "Arm or contrast", "CPM, NLST501 (95% CI)", "CPM, LIDC-IDRI test (95% CI)"]]
    sN, sL = PC["sets"]["nlst501"], PC["sets"]["lidc_test"]
    for k in sN["per_arm"]:
        a_, b_ = sN["per_arm"][k], sL["per_arm"].get(k)
        rows.append(["Per arm", armlab(k), f"{a_['cpm']:.3f} ({a_['cpm_ci'][0]:.3f}–{a_['cpm_ci'][1]:.3f})", f"{b_['cpm']:.3f} ({b_['cpm_ci'][0]:.3f}–{b_['cpm_ci'][1]:.3f})" if b_ else "n/a"])
    for k in sN["arm_differences"]:
        rows.append(["Difference", lab(k), B.cpmd(sN["arm_differences"][k]), B.cpmd(sL["arm_differences"][k]) if k in sL["arm_differences"] else "n/a"])
    tbl(d, "**Table S7d** POST HOC: subsolid-only competition performance metric (sensitivity over subsolid nodules, false positives over all scans)", rows, [3.8, 4, 4, 4],
        [f"Subsolid nodules: NLST501 n = {sN['n_subsolid']}, LIDC-IDRI test n = {sL['n_subsolid']}. YOLO11n arms average seeds 0–2. CI, confidence interval; CPM, competition performance metric (mean sensitivity at 1/8 to 8 false positives per scan); FROC, free-response receiver operating characteristic"])
    # ---------------- Fig. S1
    from PIL import Image
    f = f"{P}/results/figures/posthoc_tf_normalised.png"; im = Image.open(f); w = 15.0
    d.add_picture(f, width=Cm(w)); d.paragraphs[-1].alignment = WD_ALIGN_PARAGRAPH.CENTER
    d.paragraphs[-1].paragraph_format.page_break_before = True; d.paragraphs[-1].paragraph_format.keep_with_next = True
    cap = next(l for l in blk.split("\n") if "Fig. S1**" in l).split("Caption: ", 1)[1]
    B.para(d, cap, after=4)
    d.save(f"{OUT}/ESM_1.docx"); print("built out/ESM_1.docx")


def n_(x): return f"{x:,}"


# ---------------------------------------------------------------------------------------------------- CLAIM 2024 (Online Resource 2)
CLAIM = [  # (section, abbreviated item)  - 44 items in the order of Tejani et al 2024 (topics checked against PMC11304031, 19/12/2026)
    ("Title or abstract", "Identification as a study of AI methodology, specifying the category of technology used"),
    ("Abstract", "Structured summary of design, data, partitions, statistics, outcomes and availability of software, data and models"),
    ("Introduction", "Scientific and clinical background, current practice, rationale and intended role of the AI approach"),
    ("Introduction", "Study aims, objectives and hypotheses"),
    ("Methods – study design", "Prospective or retrospective study"),
    ("Methods – study design", "Study goal, intended use, prediction target and type of modeling"),
    ("Methods – data", "Data sources, including public data, and how well they match the intended population"),
    ("Methods – data", "Inclusion and exclusion criteria; how eligible cases were identified and selected"),
    ("Methods – data", "Data preprocessing steps, software and settings"),
    ("Methods – data", "Selection of data subsets, if applicable"),
    ("Methods – data", "De-identification methods and regulatory compliance"),
    ("Methods – data", "Handling of missing data"),
    ("Methods – data", "Image acquisition protocol"),
    ("Methods – reference standard", "Definition of the reference standard in replicable detail"),
    ("Methods – reference standard", "Rationale for the reference standard and its limitations"),
    ("Methods – reference standard", "Source of annotations; number and qualifications of annotators"),
    ("Methods – reference standard", "Annotation methods for the test set, tools and versions"),
    ("Methods – reference standard", "Inter- and intrarater variability and resolution of discrepancies"),
    ("Methods – data partitions", "How data were assigned to training, validation and test partitions; proportions"),
    ("Methods – data partitions", "Level at which partitions are disjoint"),
    ("Methods – testing data", "Size of the test set and how it was determined"),
    ("Methods – model", "Detailed model description or reference, with modifications"),
    ("Methods – model", "Software libraries, frameworks, packages and hardware"),
    ("Methods – model", "Initialization of model parameters, including transfer learning"),
    ("Methods – training", "Training details: augmentation, hyperparameters, stopping criteria, objective function"),
    ("Methods – training", "Method to select the final model"),
    ("Methods – training", "Ensembling techniques"),
    ("Methods – evaluation", "Performance metrics relevant to the clinical problem; comparison with published models"),
    ("Methods – evaluation", "Statistical measures of significance and uncertainty; statistical software"),
    ("Methods – evaluation", "Robustness or sensitivity analysis"),
    ("Methods – evaluation", "Methods for explainability or interpretability, if used"),
    ("Methods – evaluation", "Internal evaluation and differences from the training data"),
    ("Methods – evaluation", "External testing data and differences, or justification of its absence"),
    ("Methods – evaluation", "Clinical trial registration, if applicable"),
    ("Results – data", "Numbers of participants, examinations and images included and excluded; flow diagram"),
    ("Results – data", "Demographic and clinical characteristics of each partition"),
    ("Results – model performance", "Performance on all data partitions and subgroups with uncertainty"),
    ("Results – model performance", "Diagnostic accuracy estimates with confidence intervals; ROC analysis; class imbalance"),
    ("Results – model performance", "Failure analysis of incorrectly classified cases"),
    ("Discussion", "Study limitations, including biases, statistical uncertainty and generalizability"),
    ("Discussion", "Implications for practice, intended use and possible clinical role"),
    ("Other information", "Where the full protocol or additional technical details can be accessed"),
    ("Other information", "Availability of software, trained models and data"),
    ("Other information", "Sources of funding and role of funders; independence of authors"),
]
# locations: list of (label, anchor text used to find the printed page in out/Manuscript_JJR.pdf, or None)
MM = "Materials and methods"
LOC = [
    [("Title; Abstract (Materials and methods)", None)],
    [("Abstract (structured)", None), ("Declarations – Data and Code availability", "Code availability")],
    [("Introduction, paragraphs 1–3", "Low-dose computed tomography (CT) screening reduces")],
    [("Introduction, paragraph 4", "We therefore asked a narrow question")],
    [(f"{MM} – Ethics, study design and reporting (retrospective)", "This retrospective study used only public")],
    [("Introduction, paragraph 4", "We therefore asked a narrow question"), (f"{MM} – Input encoding and front-end arms; Endpoints", "Input encoding and front-end arms")],
    [(f"{MM} – Data", "The development data were LIDC-IDRI"), ("Table 1", "Table 1 Datasets")],
    [(f"{MM} – Data (slice thickness ≤ 2.5 mm; reference-nodule rules; 492 of 501 series)", "The external test set was LIDC-annot-NLST501")],
    [(f"{MM} – Data (1-mm resampling, HU); Input encoding", "All CT volumes were linearly resampled"), ("Online Resource 1, Supplementary methods", None)],
    [(f"{MM} – Data (primary subsolid set; size bins in Endpoints)", "The 456 subsolid nodules")],
    [(f"{MM} – Ethics, study design and reporting (public de-identified TCIA data)", "This retrospective study used only public"), ("Declarations – Ethics approval", "Ethics approval")],
    [(f"{MM} – Data (9 series without nodule marks; 2 nodules of unknown type)", "Nine series carried only")],
    [(f"{MM} – Data (public collections; acquisition as described by the providers [22, 23])", "The development data were LIDC-IDRI")],
    [(f"{MM} – Data (≥ 3 of 4 readers on LIDC-IDRI, ≥ 2 readers on NLST501; type from reader texture ratings)", "A reference nodule had marks from at least 3")],
    [(f"{MM} – Data", "The two reader thresholds"), ("Discussion, limitations paragraph", "This study has several limitations")],
    [(f"{MM} – Data (LIDC-IDRI: up to four thoracic radiologists [22]; NLST501 multi-reader marks [23])", "The external test set was LIDC-annot-NLST501")],
    [(f"{MM} – Data (multi-reader marks of the public collections [22, 23])", "On NLST501, nodule type was the median")],
    [(f"{MM} – Deviations (type linkage check); Results – high reader agreement; Discussion, limitations paragraph (Krippendorff's alpha)", "Type linkage check")],
    [(f"{MM} – Data (participant-level split, seed 13)", "Scans were split by participant")],
    [(f"{MM} – Data (participant level; NLST501 external, one series per participant)", "Each of its 501 annotated series")],
    [(f"{MM} – Data (all eligible scans used; no sample-size calculation)", "The external test set was LIDC-annot-NLST501")],
    [(f"{MM} – Input encoding and front-end arms; Detectors and training", "Detectors and training"), ("Online Resource 1, Supplementary methods", None)],
    [(f"{MM} – Ethics, study design and reporting (GPU, software versions)", "All models were trained on one NVIDIA")],
    [(f"{MM} – Detectors and training (COCO-pretrained YOLO; RetinaNet from scratch; adapters started at A0)", "The primary detector was YOLO11n")],
    [(f"{MM} – Detectors and training", "The primary detector was YOLO11n"), ("Online Resource 1, Supplementary methods; Table S5", None)],
    [(f"{MM} – Detectors and training (best-on-validation checkpoint; RetinaNet final weights)", "Each YOLO11n arm was trained with seeds")],
    [(f"{MM} – Endpoints (per-nodule detection averaged over three seeds; no model ensembling)", "For arm A, nodule i received")],
    [(f"{MM} – Inference, linking and scoring; Endpoints (sensitivity at 1 FP/scan, CPM)", "Inference, linking and scoring")],
    [(f"{MM} – Statistics (participant-level bootstrap; statsmodels 0.15.0)", "CIs came from 10,000")],
    [(f"{MM} – Statistics (post hoc analyses); Results – Post hoc analyses", "Post hoc analyses."), ("Online Resource 1, Table S7", None)],
    [("Results – Learned transfer functions; Fig. 3", "All A1 runs learned similar"), ("Online Resource 1, Fig. S1", None)],
    [("Results – LIDC-IDRI test set and replications", "On the LIDC-IDRI test set"), ("Online Resource 1, Table S4", None)],
    [(f"{MM} – Data (external NLST501); Discussion (shift from LIDC-IDRI to NLST501)", "Our data show the known subsolid gap")],
    [("Not applicable (retrospective secondary analysis of public data; protocol committed to Git before training)", None)],
    [(f"{MM} – Data (scans, series and nodules included and excluded)", "The external test set was LIDC-annot-NLST501"), ("Table 1", "Table 1 Datasets")],
    [("Table 1 (nodule type and size per partition); demographic characteristics were not analyzed", "Table 1 Datasets")],
    [("Results – Primary endpoint and H2; Secondary analyses; Tables 2–3", "Primary endpoint and H2"), ("Online Resource 1, Tables S2, S4", None)],
    [("Results; Tables 2–3; Fig. 2 (FROC curves)", "Secondary analyses on NLST501")],
    [("Results – Vessel and pleural context; Fig. 5 (missed nodules)", "A0 subsolid sensitivity rose with vessel contact"), ("Discussion, paragraph 5", "Unadjusted subsolid sensitivity rose")],
    [("Discussion, limitations paragraph", "This study has several limitations")],
    [("Discussion, paragraph 1", "In this prespecified study, a learnable"), ("Discussion, paragraph 7", "Our data show the known subsolid gap"), ("Conclusion", "Other strategies may be needed")],
    [(f"{MM} – Ethics, study design and reporting (protocol and amendments, Git commits)", "The protocol (version 1) and both amendments"), ("Declarations – Code availability", "Code availability")],
    [("Declarations – Data availability; Code availability", "Data availability")],
    [("Declarations – Funding (none); Competing interests", "Funding")],
]
assert len(CLAIM) == len(LOC) == 44


def pdf_pages():
    import pypdf
    r = pypdf.PdfReader(f"{OUT}/Manuscript_JJR.pdf"); pages = []
    for p in r.pages: pages.append(re.sub(r"\s+", " ", p.extract_text() or ""))
    intro = next(i for i, t in enumerate(pages) if re.search(r"\bIntroduction\b", t) and "Low-dose computed tomography" in t)
    return pages, intro


def find_page(pages, intro, anchor):
    a = re.sub(r"\s+", " ", anchor)
    for i in range(intro, len(pages)):
        if a in pages[i]: return i - intro + 1
    for i in range(intro, len(pages)):  # line numbers or hyphenation can split a long anchor: try its first three words
        if " ".join(a.split()[:3]) in pages[i]: return i - intro + 1
    return None


def esm2():
    pages, intro = pdf_pages(); d = doc(landscape=True)
    header(d, "Online Resource 2", "CLAIM 2024 checklist (Checklist for Artificial Intelligence in Medical Imaging, 2024 update) with the location of each item "
           "in the manuscript. Page numbers are the printed page numbers of the main text (page 1 = Introduction); the title page and abstract are unnumbered.")
    B.para(d, "Item topics follow Tejani AS, Klontzas ME, Gatti AA, et al. Checklist for Artificial Intelligence in Medical Imaging (CLAIM): 2024 update. "
           "Radiol Artif Intell. 2024;6:e240300 (doi: 10.1148/ryai.240300). Item wording is abbreviated; see the source for the full text.", size=9, after=6)
    rows = [["No.", "Section", "Item (abbreviated)", "Where reported (section; page)"]]; missing = []
    for i, ((sec, item), locs) in enumerate(zip(CLAIM, LOC), 1):
        parts = []
        for labl, anc in locs:
            if anc is None: parts.append(labl); continue
            pg = find_page(pages, intro, anc)
            if pg is None: missing.append((i, anc)); parts.append(labl)
            else: parts.append(f"{labl}; p. {pg}")
        rows.append([str(i), sec, item, " | ".join(parts).replace(" | ", "; ")])
    tbl(d, "**CLAIM 2024 checklist**", rows, [0.8, 3.6, 8.2, 11.0], ["AI, artificial intelligence; CPM, competition performance metric; FP, false positive; FROC, free-response "
                                                                     "receiver operating characteristic; GPU, graphics processing unit; HU, Hounsfield units; TCIA, The Cancer Imaging Archive"], textw=24.6, left=True)
    d.save(f"{OUT}/ESM_2.docx"); print("built out/ESM_2.docx; anchors not found:", missing)
    return missing


if __name__ == "__main__":
    esm1(); esm2()
