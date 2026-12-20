"""Bài 15 (Japanese Journal of Radiology, Original article). Adapted from ~/paper12/manuscript/build_docx.py.
Builds out/Manuscript_JJR.docx straight from draft_v1.md (text) and results/analysis.json (Tables 1-4), following COMPLIANCE_JJR.md:
  - Times New Roman 10 pt, A4, double spacing; real Word tables; native OMML equations (eqs_p15.py), numbered (1)-(6).
  - Order, each on a new page: title page -> abstract -> text (Introduction ... Conclusion) -> Declarations -> References
    -> Tables 1-4 (one per page) -> figure captions -> Figs 1-5 (one per page).
  - Section 1 (title page, abstract) has no page number; section 2 starts at the Introduction with page 1. The only Word field in the
    file is the PAGE field in the section-2 footer (JJR asks for automatic page numbers); no REF/SEQ/TOC fields, citations are plain text.
  - [[...]] placeholders stay visible, highlighted yellow.
Run manuscript/make_figs.py first (figure files). usage: ~/paper_fm/venv/bin/python manuscript/build_docx.py"""
import os, re, json
from docx import Document
from docx.shared import Pt, Cm
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_BREAK, WD_COLOR_INDEX
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.enum.section import WD_SECTION
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from omml import eq_paragraph, inline_math
from eqs_p15 import EQS, INLINE

H = os.path.dirname(os.path.abspath(__file__)); P = os.path.dirname(H); OUT = f"{H}/out"; os.makedirs(OUT, exist_ok=True)
FONT = "Times New Roman"; SIZE = 10; TEXTW = 15.9  # cm, A4 with 2.54-cm margins
RES = json.load(open(f"{P}/results/analysis.json"))
MD = open(f"{H}/draft_v1.md").read()


# ------------------------------------------------------------------------------------------------------------------ basic styling
def base(doc):
    st = doc.styles["Normal"]; st.font.name = FONT; st.font.size = Pt(SIZE); st.element.rPr.rFonts.set(qn("w:eastAsia"), FONT)
    pf = st.paragraph_format; pf.line_spacing = 2.0; pf.space_after = Pt(0); pf.space_before = Pt(0)
    for name in ("List Bullet",):
        s = doc.styles[name]; s.font.name = FONT; s.font.size = Pt(SIZE)
    s = doc.sections[0]
    s.page_height, s.page_width = Cm(29.7), Cm(21.0); s.left_margin = s.right_margin = s.top_margin = s.bottom_margin = Cm(2.54)
    z = doc.settings.element.find(qn("w:zoom"))
    if z is not None and z.get(qn("w:percent")) is None: z.set(qn("w:percent"), "100")
    cp = doc.core_properties; cp.author = "Quang-Tuyen Lai"; cp.last_modified_by = ""; cp.comments = ""; cp.title = TITLE


def page_field_footer(section):
    """Footer with the PAGE field (the only field in the document), numbering restarts at 1."""
    section.footer.is_linked_to_previous = False
    fp = section.footer.paragraphs[0]; fp.alignment = WD_ALIGN_PARAGRAPH.CENTER; r = fp.add_run(); r.font.name = FONT; r.font.size = Pt(SIZE)
    f1 = OxmlElement("w:fldChar"); f1.set(qn("w:fldCharType"), "begin"); it = OxmlElement("w:instrText"); it.set(qn("xml:space"), "preserve"); it.text = " PAGE "
    f2 = OxmlElement("w:fldChar"); f2.set(qn("w:fldCharType"), "separate"); t = OxmlElement("w:t"); t.text = "1"
    f3 = OxmlElement("w:fldChar"); f3.set(qn("w:fldCharType"), "end"); r._r.extend([f1, it, f2, t, f3])
    ln = OxmlElement("w:lnNumType"); ln.set(qn("w:countBy"), "1"); ln.set(qn("w:restart"), "continuous"); ln.set(qn("w:distance"), "283")
    section._sectPr.find(qn("w:pgMar")).addnext(ln)
    pg = OxmlElement("w:pgNumType"); pg.set(qn("w:start"), "1"); ln.addnext(pg)  # schema order: pgMar, lnNumType, pgNumType


# ------------------------------------------------------------------------------------------------------------------ inline markup
def tq(t):  # typographic quotes and apostrophes
    t = re.sub(r'"([^"]*)"', "\u201c\\1\u201d", t).replace("'", "\u2019")
    t = re.sub(r"\bn = (?=\d)", "n\u00a0=\u00a0", t); return re.sub(r"([<>≥≤]) (?=\d)", "\\1\u00a0", t)  # no line break inside "n = 456" or "< 6"


TOK = re.compile(r"(\$[^$]+\$|\[\[.*?\]\]|\*\*[^*]+\*\*|\*[^*\s][^*]*\*|\^[^^\s]+\^)")
def runs(p, text, size=None, bold=False, italic=False):
    for part in TOK.split(text):
        if not part: continue
        if part.startswith("$"):
            assert part in INLINE, f"no OMML for inline math {part}"; inline_math(p, INLINE[part]); continue
        b, i, hl, sp = bold, italic, False, False
        if part.startswith("[["): hl = True
        elif part.startswith("^") and part.endswith("^") and len(part) > 2: part = part[1:-1]; sp = True
        elif part.startswith("**"): part = part[2:-2]; b = True
        elif part.startswith("*"): part = part[1:-1]; i = True
        if "[[" in part and not hl:  # placeholder inside bold text
            for q in re.split(r"(\[\[.*?\]\])", part):
                if q: r = p.add_run(tq(q)); r.bold = b; r.italic = i; r.font.highlight_color = WD_COLOR_INDEX.YELLOW if q.startswith("[[") else None
            continue
        r = p.add_run(tq(part)); r.bold = b; r.italic = i; r.font.superscript = sp or None
        if hl: r.font.highlight_color = WD_COLOR_INDEX.YELLOW
        if size: r.font.size = Pt(size)


PB = [False]  # a pending page break is applied to the next paragraph (page_break_before), so no empty paragraph is left behind
def _pb(p):
    if PB[0]: p.paragraph_format.page_break_before = True; PB[0] = False


def para(doc, text, bold=False, size=None, align=None, keep=False, indent=False, spacing=None, after=None):
    p = doc.add_paragraph(); _pb(p); runs(p, text, size, bold)
    if align is not None: p.alignment = align
    if keep: p.paragraph_format.keep_with_next = True
    if indent: p.paragraph_format.first_line_indent = Cm(0.75)
    if spacing: p.paragraph_format.line_spacing = spacing
    if after is not None: p.paragraph_format.space_after = Pt(after)
    return p


def heading(doc, text, level):  # level 1 bold 12 pt, level 2 bold 10 pt, level 3 bold italic run-in (handled in text)
    p = doc.add_paragraph(); _pb(p); r = p.add_run(tq(text)); r.bold = True; r.font.size = Pt(12 if level == 1 else SIZE)
    p.paragraph_format.space_before = Pt(6); p.paragraph_format.keep_with_next = True; return p


def page_break(doc): PB[0] = True


# ------------------------------------------------------------------------------------------------------------------ tables
def table(doc, cells, widths, notes, size=8, bold_rows=()):
    nc = len(cells[0]); tb = doc.add_table(rows=len(cells), cols=nc); tb.alignment = WD_TABLE_ALIGNMENT.CENTER; tb.autofit = False
    for i, row in enumerate(cells):
        for j in range(nc):
            p = tb.cell(i, j).paragraphs[0]; p.paragraph_format.line_spacing = 1.0; p.paragraph_format.space_before = Pt(1); p.paragraph_format.space_after = Pt(1)
            if j > 0: p.alignment = WD_ALIGN_PARAGRAPH.CENTER
            txt = row[j]
            if txt.startswith("  "): txt = txt[2:]; p.paragraph_format.left_indent = Cm(0.3)
            runs(p, txt, size, bold=(i == 0 or i in bold_rows))
    ws = [TEXTW * w / sum(widths) for w in widths]
    for row in tb.rows:
        for c, w in zip(row.cells, ws): c.width = Cm(w)
    for gc, w in zip(tb._tbl.tblGrid.findall(qn("w:gridCol")), ws): gc.set(qn("w:w"), str(int(w / 2.54 * 1440)))
    for i, row in enumerate(cells[1:], 1):  # group-header rows and placeholder rows: span the empty trailing cells
        j = max(k for k in range(nc) if row[k])
        if j < nc - 1: tb.cell(i, j).merge(tb.cell(i, nc - 1))
    b = OxmlElement("w:tblBorders")
    for edge, val in (("top", "single"), ("left", "nil"), ("bottom", "single"), ("right", "nil"), ("insideH", "nil"), ("insideV", "nil")):
        e = OxmlElement(f"w:{edge}"); e.set(qn("w:val"), val); e.set(qn("w:sz"), "6"); b.append(e)
    pr = tb._tbl.tblPr; nxt = next((e for e in pr if e.tag in (qn("w:shd"), qn("w:tblLayout"), qn("w:tblCellMar"), qn("w:tblLook"))), None)
    nxt.addprevious(b) if nxt is not None else pr.append(b)  # schema order inside w:tblPr
    for c in tb.rows[0].cells:
        tcPr = c._tc.get_or_add_tcPr(); bb = OxmlElement("w:tcBorders"); e = OxmlElement("w:bottom"); e.set(qn("w:val"), "single"); e.set(qn("w:sz"), "6"); bb.append(e); tcPr.append(bb)
    for ri, row in enumerate(tb.rows):
        trPr = row._tr.get_or_add_trPr(); trPr.append(OxmlElement("w:cantSplit"))
        if ri == 0: trPr.append(OxmlElement("w:tblHeader"))
    for n in notes: para(doc, n, size=8, spacing=1.0, after=2)


def pct(c): return f"{100 * c['est']:.1f} ({100 * c['ci'][0]:.1f}–{100 * c['ci'][1]:.1f})".replace("-", "−") if c.get("est") is not None else "n/a"
def pp(c): return f"{100 * c['est']:+.1f} ({100 * c['ci'][0]:+.1f} to {100 * c['ci'][1]:+.1f})".replace("-", "−")
def cpmd(c): return f"{c['est']:+.3f} ({c['ci'][0]:+.3f} to {c['ci'][1]:+.3f})".replace("-", "−")
def n_(x): return f"{x:,}"
ARMNAME = {"A0_11n": "A0, fixed lung window", "A1_11n": "A1, learnable transfer function", "A2_11n": "A2, free 24-to-3 mixing",
           "A3_11n": "A3, three fixed windows", "A0_retina": "A0, fixed lung window", "A1_retina": "A1, learnable transfer function",
           "A0_26n": "A0, fixed lung window", "A1_26n": "A1, learnable transfer function"}


def tables():
    D = RES["data"]; T = []
    # Table 1. Data. LIDC counts: analysis.json (val/test) and ~/paper13/data/meta/nodules.csv (training; also scans with >= 1 reference nodule and size bins)
    lidc = {"train": dict(scans=629, part=423, n=834, solid=694, ps=75, ns=65, unk=0, sz=(67, 418, 250, 99)),
            "val": dict(scans=D["lidc_val"]["n_scans"], part=62, n=D["lidc_val"]["n_reference"], solid=107, ps=13, ns=1, unk=0, sz=(18, 66, 27, 10)),
            "test": dict(scans=D["lidc_test"]["n_scans"], part=123, n=D["lidc_test"]["n_reference"], solid=201, ps=14, ns=22, unk=0, sz=(25, 112, 66, 34))}
    bt = D["nlst501"]["by_type"]
    nl = dict(scans=D["nlst501"]["n_scans"], part=457, n=D["nlst501"]["n_reference"], solid=bt["solid"], ps=bt["partsolid"], ns=bt["nonsolid"], unk=bt["unknown"], sz=(855, 511, 191, 55))
    assert lidc["val"]["solid"] == D["lidc_val"]["by_type"]["solid"] and lidc["test"]["ns"] == D["lidc_test"]["by_type"]["nonsolid"]
    cols = [lidc["train"], lidc["val"], lidc["test"], nl]
    rows = [["", "LIDC-IDRI training", "LIDC-IDRI validation", "LIDC-IDRI test", "LIDC-annot-NLST501 (external test)"],
            ["Scans (series)"] + [n_(c["scans"]) for c in cols],
            ["Participants with ≥ 1 reference nodule"] + [n_(c["part"]) for c in cols],
            ["Reference standard"] + ["≥ 3 of 4 readers, ≥ 3 mm"] * 3 + ["≥ 2 readers, ≥ 3 mm"],
            ["Reference nodules"] + [n_(c["n"]) for c in cols],
            ["  Solid"] + [n_(c["solid"]) for c in cols],
            ["  Part-solid"] + [n_(c["ps"]) for c in cols],
            ["  Nonsolid (ground-glass)"] + [n_(c["ns"]) for c in cols],
            ["  Unknown type"] + [n_(c["unk"]) for c in cols],
            ["  Subsolid (part-solid + nonsolid)"] + [n_(c["ps"] + c["ns"]) for c in cols],
            ["Reference nodules by mean diameter, mm"] + [""] * 4]
    for lab, i in (("  3 to < 6", 0), ("  6 to < 10", 1), ("  10 to < 20", 2), ("  ≥ 20", 3)): rows.append([lab] + [n_(c["sz"][i]) for c in cols])
    for c in cols: assert c["solid"] + c["ps"] + c["ns"] + c["unk"] == c["n"] == sum(c["sz"]), c
    T.append(("**Table 1** Datasets and reference nodules", rows, [4.2, 2.3, 2.3, 2.3, 2.9],
              ["Nodule type on LIDC-IDRI: median reader texture score (1–2 nonsolid, 3–4 part-solid, 5 solid). On NLST501: median of the "
               "three-level reader texture rating, with a median of 2.5 counted as solid (locked before training)",
               "LIDC-IDRI, Lung Image Database Consortium and Image Database Resource Initiative; NLST501, LIDC-annot-NLST501"], ()))
    # Table 2. Sensitivity at the operating point on NLST501
    S = RES["sensitivity_at_op"]["nlst501"]
    rows = [["Detector and arm", f"Subsolid (n = {n_(S['A0_11n']['subsolid']['n'])})", f"Solid (n = {n_(S['A0_11n']['solid']['n'])})",
             f"Nonsolid (n = {S['A0_11n']['nonsolid']['n']})", f"Part-solid (n = {S['A0_11n']['partsolid']['n']})", f"All (n = {n_(S['A0_11n']['all']['n'])})"]]
    rows.append(["*YOLO11n (seeds 0–2 averaged)*", "", "", "", "", ""])
    for k in ("A0_11n", "A1_11n", "A2_11n", "A3_11n"): rows.append([ARMNAME[k]] + [pct(S[k][g]) for g in ("subsolid", "solid", "nonsolid", "partsolid", "all")])
    rows.append(["*3D RetinaNet (seed 0)*", "", "", "", "", ""])
    for k in ("A0_retina", "A1_retina"): rows.append([ARMNAME[k]] + [pct(S[k][g]) for g in ("subsolid", "solid", "nonsolid", "partsolid", "all")])
    rows.append(["*YOLO26n (seed 0)*", "", "", "", "", ""])
    for k in ("A0_26n", "A1_26n"): rows.append([ARMNAME[k]] + [pct(S[k][g]) for g in ("subsolid", "solid", "nonsolid", "partsolid", "all")])
    T.append(("**Table 2** Sensitivity at the operating point (1 false positive per scan on LIDC-IDRI validation) on NLST501, by arm and nodule type",
              rows, [3.6, 2.5, 2.5, 2.5, 2.5, 2.5],
              ["Values are sensitivity, % (95% CI). YOLO11n values average the per-nodule detection over three seeds. 95% CIs are from 10,000 "
               "participant-level bootstrap resamples. Two NLST501 nodules of unknown type are counted only in the All column",
               "CI, confidence interval"], ()))
    # Table 3. Paired contrasts on NLST501
    C = RES["contrasts"]["nlst501"]; CP = RES["cpm"]["nlst501"]["arm_differences"]; HA = RES["high_agreement"]
    rows = [["Contrast", f"Subsolid (n = {C['A1-A0_11n']['subsolid']['n']})", f"Solid (n = {n_(C['A1-A0_11n']['solid']['n'])})",
             f"All (n = {n_(C['A1-A0_11n']['all']['n'])})", "CPM difference"]]
    lab = {"A1-A0_11n": "A1 − A0^a^", "A2-A0_11n": "A2 − A0", "A2-A1_11n": "A2 − A1", "A3-A0_11n": "A3 − A0", "A3-A2_11n": "A3 − A2", "A1-A0_retina": "A1 − A0"}
    rows.append(["*YOLO11n (seeds 0–2 averaged)*", "", "", "", ""])
    for k in ("A1-A0_11n", "A2-A0_11n", "A2-A1_11n", "A3-A0_11n", "A3-A2_11n"):
        r = [lab[k], pp(C[k]["subsolid"]), pp(C[k]["solid"]), pp(C[k]["all"]), cpmd(CP[k])]
        if k == "A1-A0_11n": r[1:3] = [f"**{x}**" for x in r[1:3]]  # primary endpoint and H2 in bold
        rows.append(r)
    rows.append([f"A1 − A0, high reader agreement^b^", pp(HA["primary"]), pp(HA["H2"]), "–", "–"])
    rows.append(["*3D RetinaNet (seed 0)*", "", "", "", ""])
    rows.append([lab["A1-A0_retina"], pp(C["A1-A0_retina"]["subsolid"]), pp(C["A1-A0_retina"]["solid"]), pp(C["A1-A0_retina"]["all"]), cpmd(CP["A1-A0_retina"])])
    rows.append(["*YOLO26n (seed 0)*", "", "", "", ""])
    rows.append(["A1 − A0", pp(C["A1-A0_26n"]["subsolid"]), pp(C["A1-A0_26n"]["solid"]), pp(C["A1-A0_26n"]["all"]), cpmd(CP["A1-A0_26n"])])
    assert abs(C["A1-A0_11n"]["subsolid"]["est"] - RES["primary"]["est"]) < 1e-9
    T.append(("**Table 3** Paired differences in sensitivity and CPM on NLST501", rows, [3.3, 2.9, 2.9, 2.9, 3.8],
              ["Sensitivity differences are percentage points (95% CI); CPM differences are on the 0–1 scale (95% CI). All CIs are from "
               "10,000 participant-level paired bootstrap resamples",
               "^a^ Primary endpoint (subsolid column; H1 required a lower bound above 0) and key secondary endpoint H2 (solid column; "
               "non-inferiority margin −3 percentage points)",
               f"^b^ Nodules on whose type (subsolid or solid) at least 75% of readers agreed (subsolid n = {HA['primary']['n']}, solid n = {HA['H2']['n']})",
               "Signs of values that round to zero show the direction of the unrounded value. –, not calculated",
               "CI, confidence interval; CPM, competition performance metric (mean sensitivity at 1/8 to 8 false positives per scan)"], ()))
    # Table 4. Model size, computation and training time
    De = RES["descriptive"]; TM = json.load(open(f"{P}/results/timing.json"))
    def inf(r): v = r["inference_s_per_scan"]; return f"{v['median']:.1f} ({v['iqr'][0]:.1f}–{v['iqr'][1]:.1f})"
    rows = [["Detector and arm", "Parameters", "Trainable adapter parameters", "GFLOPs^a^", "Epochs or iterations^b^", "Training time^c^", "Inference, s per scan^d^"]]
    rows.append(["*YOLO11n*", "", "", "", "", "", ""])
    for a in ("A0", "A1", "A2", "A3"):
        rs = [De[f"{a}_11n_s{s}"] for s in (0, 1, 2)]; assert len({r["params_total"] for r in rs}) == 1
        ep = [r["epochs_run"] for r in rs]; sp = [r["s_per_epoch_median"] for r in rs]
        rows.append([ARMNAME[f"{a}_11n"], n_(rs[0]["params_total"]), n_(rs[0]["params_adapter_trainable"]), f"{rs[0]['gflops']:,.2f}",
                     f"{min(ep)}–{max(ep)} epochs", f"{min(sp):.0f}–{max(sp):.0f} s per epoch", inf(De[f"{a}_11n_s0"])])
    rows.append(["*3D RetinaNet*", "", "", "", "", "", ""])
    for a in ("A0", "A1"):
        r = De[f"{a}_retina_s0"]
        rows.append([ARMNAME[f"{a}_retina"], n_(r["params_total"]), n_(r["params_adapter_trainable"]), f"{r['gflops']:,.2f}", f"{n_(r['iterations'])} iterations",
                     f"{r['s_per_1000_iterations']:.0f} s per 1,000 iterations", inf(r)])
    rows.append(["*YOLO26n (seed 0)*", "", "", "", "", "", ""])
    for a in ("A0", "A1"):
        r = De[f"{a}_26n_s0"]
        rows.append([ARMNAME[f"{a}_26n"], n_(r["params_total"]), n_(r["params_adapter_trainable"]), f"{r['gflops']:,.2f}", f"{r['epochs_run']} epochs",
                     f"{r['s_per_epoch_median']:.0f} s per epoch", inf(r)])
    T.append(("**Table 4** Model size, computation, training and inference time", rows, [3.3, 1.8, 1.8, 1.7, 2.1, 2.8, 2.4],
              ["^a^ YOLO11n: one forward pass on a 512 × 512 slice stack; 3D RetinaNet: one forward pass on a 128 × 128 × 64 voxel patch",
               "^b^ YOLO11n: range over seeds 0–2 (early stopping); YOLO26n: seed 0 (early stopping); 3D RetinaNet: fixed schedule",
               "^c^ Median time per epoch, range over seeds (YOLO11n) or seed 0 (YOLO26n), or time per 1,000 iterations (3D RetinaNet), on one GeForce RTX 3060 "
               "shared with other jobs; indicative only. YOLO11n A0 and A1 seed 0 were resumed after a memory-guard stop (see Deviations and operational notes)",
               f"^d^ Seed 0 runs; median (interquartile range) over the same 20 NLST501 scans after 2 warm-up scans, one job at a time on the same GPU "
               f"({TM['env_yolo']['gpu'].replace('NVIDIA ', '')}, driver {TM['env_yolo']['driver']}, CUDA {TM['env_yolo']['cuda_driver_api']}); from the "
               "loaded HU volume to the final 3D candidates, file loading excluded",
               "GFLOPs, giga floating-point operations; GPU, graphics processing unit; HU, Hounsfield units"], ()))
    return T


# ------------------------------------------------------------------------------------------------------------------ draft parsing
def section(name):
    m = re.search(rf"^## {re.escape(name)}\n(.*?)(?=^## |\Z)", MD, re.S | re.M); return m.group(1)
def field(block, key):
    m = re.search(rf"^\*\*{re.escape(key)}[^*]*:\*\* ?(.*)$", block, re.M); return m.group(1).strip()


TP = section("Title page"); TITLE = field(TP, "Title")


def figure_captions():
    caps = {}
    for line in section("Proposed figures (with file mapping; captions follow JJR: bold \"Fig. n\", no full stop at the end; final files Fig1.eps/.tif etc.)").split("\n"):
        m = re.search(r"Caption: (\*\*Fig\. (\d)\*\*.*)$", line)
        if not m: continue
        c = m.group(1)
        for cut in (" Note:", " (After YOLO26n", " To do for JJR"): c = c.split(cut)[0]
        c = c.rstrip(" .").replace("on NLST501 (left) and the LIDC-IDRI test set (right)", "on (a) NLST501 and (b) the LIDC-IDRI test set")
        caps[int(m.group(2))] = c
    return caps


def body(doc, text, eq_count):
    lines = text.split("\n"); i = 0
    while i < len(lines):
        l = lines[i]
        if not l.strip() or l.strip() == "---": i += 1; continue
        if l.startswith("## "): WC[0] += words(l[3:]); heading(doc, l[3:], 1); i += 1; continue
        if l.startswith("### "): WC[0] += words(l[4:]); heading(doc, l[4:], 2); i += 1; continue
        if l.startswith("$$"):
            m = re.search(r"\\tag\{(\d+)\}", l); n = int(m.group(1)); assert n == eq_count[0] + 1, (n, eq_count)
            eq_paragraph(doc, EQS[n - 1], str(n), width_cm=TEXTW); eq_count[0] = n; WC[0] += 1; i += 1; continue
        if l.startswith("- "):
            WC[0] += words(plain(l[2:])); p = doc.add_paragraph(style="List Bullet"); runs(p, l[2:]); p.paragraph_format.line_spacing = 2.0; i += 1; continue
        WC[0] += words(plain(l)); para(doc, l, indent=False); i += 1


WC = [0]  # words of the main text, Introduction to end of Conclusion (headings included; an in-line equation counts as one word, a display equation as one)
def plain(s): return re.sub(r"\$[^$]+\$", "x", s).replace("**", "")
def words(s): return len([w for w in s.split() if re.search(r"\w", w)])


def build():
    d = Document(); base(d)
    # ---- title page (section 1, unnumbered)
    para(d, TITLE, bold=True, size=14, after=12)
    para(d, f"**Running title:** {field(TP, 'Running title')}")
    para(d, "**Authors:** Quang-Tuyen Lai^1^, Thanh-Nghia Nguyen^1,*^")
    para(d, f"^1^ {field(TP, 'Affiliation')}")
    para(d, f"^*^ **Corresponding author:** {field(TP, 'Corresponding author')}")
    para(d, f"**ORCID:** {field(TP, 'ORCID')}")
    para(d, f"**Manuscript type:** {field(TP, 'Manuscript type')}")
    wc_p = para(d, "**Word count (text from Introduction to Conclusion, including headings; excluding abstract, references, tables and figure captions):** @WC@")
    heading(d, "Acknowledgments", 2); para(d, field(TP, "Acknowledgments"))
    # ---- abstract page
    page_break(d); AB = section("Abstract"); heading(d, "Abstract", 1); abs_words = 0
    for key in ("Purpose", "Materials and methods", "Results", "Conclusion"):
        t = field(AB, key); abs_words += words(t); para(d, f"**{key}:** {t}", after=4)
    para(d, f"**Keywords:** {field(AB, 'Keywords')}")
    # ---- main text (section 2, page numbers start at 1)
    s2 = d.add_section(WD_SECTION.NEW_PAGE); page_field_footer(s2)
    ln1 = OxmlElement("w:lnNumType"); ln1.set(qn("w:countBy"), "1"); ln1.set(qn("w:restart"), "continuous"); ln1.set(qn("w:distance"), "283")
    d.sections[0]._sectPr.find(qn("w:pgMar")).addnext(ln1)
    n0 = len(d.paragraphs); eqc = [0]
    for name in ("Introduction", "Materials and methods", "Results", "Discussion"): body(d, f"## {name}\n" + section(name), eqc)
    assert eqc[0] == 6, eqc
    txt_words = WC[0]
    for r in wc_p.runs:
        if "@WC@" in r.text: r.text = r.text.replace("@WC@", n_(txt_words))
    # ---- declarations
    page_break(d); heading(d, "Declarations", 1)
    for line in section("Declarations").strip().split("\n"):
        m = re.match(r"\*\*(.+?):\*\* ?(.*)", line)
        if m: heading(d, m.group(1), 2); para(d, m.group(2))
    # ---- references
    page_break(d); heading(d, "References", 1)
    for r in [x for x in section("References").strip().split("\n") if re.match(r"\d+\. ", x)]:
        m = re.match(r"(\d+)\. (.*)", r); p = d.add_paragraph(); p.paragraph_format.left_indent = Cm(0.75); p.paragraph_format.first_line_indent = Cm(-0.75)
        runs(p, f"{m.group(1)}.\t{m.group(2)}"); p.paragraph_format.tab_stops.add_tab_stop(Cm(0.75))
    # ---- tables, one per page
    for cap, rows, widths, notes, bold_rows in tables():
        page_break(d); para(d, cap, keep=True, spacing=1.0, after=4); table(d, rows, widths, notes, bold_rows=bold_rows)
    # ---- figure captions, then figures
    caps = figure_captions(); assert sorted(caps) == [1, 2, 3, 4, 5], caps
    page_break(d); heading(d, "Figure captions", 1)
    for k in sorted(caps): para(d, caps[k], after=6)
    for k in sorted(caps):
        fp = para(d, f"**Fig. {k}**", keep=True, spacing=1.0, after=4); fp.paragraph_format.page_break_before = True  # no empty break paragraph (it can spill onto a blank page)
        f = f"{OUT}/Fig{k}.tif"; png = f"{OUT}/.fig{k}_embed.png"
        from PIL import Image
        im = Image.open(f); im.thumbnail((3000, 3000)); im.save(png)  # embedded preview (300 dpi at 16 cm); full-resolution files are separate
        w = 16.0; h = w * im.size[1] / im.size[0]
        if h > 22: w = w * 22 / h
        d.add_picture(png, width=Cm(w)); d.paragraphs[-1].alignment = WD_ALIGN_PARAGRAPH.CENTER; d.paragraphs[-1].paragraph_format.line_spacing = 1.0; os.remove(png)
    d.save(f"{OUT}/Manuscript_JJR.docx")
    print(f"built out/Manuscript_JJR.docx: abstract {abs_words} words, text {txt_words} words, equations {eqc[0]}")


if __name__ == "__main__":
    build()
