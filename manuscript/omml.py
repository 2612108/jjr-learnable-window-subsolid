"""Minimal builder for native Word equations (Office Math, OMML), so equations stay editable in Word.
Copied from ~/paper12/manuscript/omml.py (bài 12); eq_paragraph() adds a centred, numbered equation, inline_math() an in-line one."""
from docx.oxml import parse_xml
from docx.shared import Cm
from docx.enum.text import WD_TAB_ALIGNMENT

M = "http://schemas.openxmlformats.org/officeDocument/2006/math"
W = "http://schemas.openxmlformats.org/wordprocessingml/2006/main"
FONT = '<w:rPr><w:rFonts w:ascii="Cambria Math" w:hAnsi="Cambria Math"/></w:rPr>'


def _esc(s): return s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")
def v(s):  # italic variable(s)
    return f'<m:r>{FONT}<m:t xml:space="preserve">{_esc(s)}</m:t></m:r>'
def t(s):  # upright text: numbers, operators, function names
    return f'<m:r><m:rPr><m:sty m:val="p"/></m:rPr>{FONT}<m:t xml:space="preserve">{_esc(s)}</m:t></m:r>'
def txt(s):  # upright normal text (m:nor): words and function names; keeps spaces and is never parsed as a math keyword
    return f'<m:r><m:rPr><m:nor/></m:rPr><w:rPr><w:rFonts w:ascii="Times New Roman" w:hAnsi="Times New Roman"/></w:rPr><m:t xml:space="preserve">{_esc(s)}</m:t></m:r>'
def cat(*xs): return "".join(xs)
def sub(b, s): return f"<m:sSub><m:e>{b}</m:e><m:sub>{s}</m:sub></m:sSub>"
def sup(b, s): return f"<m:sSup><m:e>{b}</m:e><m:sup>{s}</m:sup></m:sSup>"
def subsup(b, s, p): return f"<m:sSubSup><m:e>{b}</m:e><m:sub>{s}</m:sub><m:sup>{p}</m:sup></m:sSubSup>"
def frac(n, d): return f"<m:f><m:num>{n}</m:num><m:den>{d}</m:den></m:f>"
def par(x, l="(", r=")"):
    return f'<m:d><m:dPr><m:begChr m:val="{l}"/><m:endChr m:val="{r}"/></m:dPr><m:e>{x}</m:e></m:d>'
def nary(ch, lo, hi, body):
    hide = '<m:supHide m:val="1"/>' if hi == "" else ""
    return (f'<m:nary><m:naryPr><m:chr m:val="{ch}"/><m:limLoc m:val="undOvr"/>{hide}</m:naryPr>'
            f"<m:sub>{lo}</m:sub><m:sup>{hi}</m:sup><m:e>{body}</m:e></m:nary>")
def func_lim(name, lim, body):  # e.g. max over a set, written below the operator
    return (f"<m:func><m:fName><m:limLow><m:e>{t(name)}</m:e><m:lim>{lim}</m:lim></m:limLow></m:fName>"
            f"<m:e>{body}</m:e></m:func>")
def func(name, body): return f"<m:func><m:fName>{txt(name)}</m:fName><m:e>{body}</m:e></m:func>"
def tilde(x): return f'<m:acc><m:accPr><m:chr m:val="&#771;"/></m:accPr><m:e>{x}</m:e></m:acc>'
def hat(x): return f'<m:acc><m:accPr><m:chr m:val="&#770;"/></m:accPr><m:e>{x}</m:e></m:acc>'
def norm(x): return par(x, "‖", "‖")


def eq_paragraph(doc, xml, label, width_cm=16.0):
    """Centred equation with its number right-aligned: <tab> equation <tab> (label)."""
    p = doc.add_paragraph()
    ts = p.paragraph_format.tab_stops
    ts.add_tab_stop(Cm(width_cm / 2), WD_TAB_ALIGNMENT.CENTER); ts.add_tab_stop(Cm(width_cm), WD_TAB_ALIGNMENT.RIGHT)
    p.add_run("\t")
    p._p.append(parse_xml(f'<m:oMath xmlns:m="{M}" xmlns:w="{W}">{xml}</m:oMath>'))
    p.add_run(f"\t({label})")
    return p




def eq_table(doc, xml, label, width_cm=16.0):
    """Medical Physics format: equation in a borderless 3-column table (spacer | equation | number)."""
    from docx.enum.text import WD_ALIGN_PARAGRAPH
    tb = doc.add_table(rows=1, cols=3); tb.autofit = False; w = [width_cm * 0.15, width_cm * 0.7, width_cm * 0.15]
    for c, wc in zip(tb.rows[0].cells, w): c.width = Cm(wc)
    tblPr = tb._tbl.tblPr; tblPr.append(parse_xml(f'<w:tblBorders xmlns:w="{W}">' + "".join(f'<w:{b} w:val="nil"/>' for b in ("top", "left", "bottom", "right", "insideH", "insideV")) + "</w:tblBorders>"))
    p = tb.rows[0].cells[1].paragraphs[0]; p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p._p.append(parse_xml(f'<m:oMath xmlns:m="{M}" xmlns:w="{W}">{xml}</m:oMath>'))
    q = tb.rows[0].cells[2].paragraphs[0]; q.alignment = WD_ALIGN_PARAGRAPH.RIGHT; q.add_run(f"({label})")
    return tb


def inline_math(p, xml):
    """Append an in-line OMML equation to paragraph p (no field codes)."""
    p._p.append(parse_xml(f'<m:oMath xmlns:m="{M}" xmlns:w="{W}">{xml}</m:oMath>'))
